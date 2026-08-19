import os
import ssl
import tempfile
import time

import requests
import urllib3
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, pkcs12, PrivateFormat
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.ssl_ import create_urllib3_context

from ..conts import CRM_MAX_RETRIES, CRM_BACKOFF_FACTOR, HEALTH_CHECK_TIMEOUT_SECONDS
from .opensearch_repository import OpenSearchRepository

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

CERTIFICATES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "certificates")
DEV_CERT_PATH = os.path.join(CERTIFICATES_DIR, "dev_client.pfx")
PROD_CERT_PATH = os.path.join(CERTIFICATES_DIR, "prod_client.pfx")


class Pkcs12Adapter(HTTPAdapter):

    def __init__(self, pfx_path: str, pfx_password: str, **kwargs):
        self.pfx_path = pfx_path
        self.pfx_password = pfx_password
        super().__init__(**kwargs)

    def init_poolmanager(self, *args, **kwargs):
        ctx = create_urllib3_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with open(self.pfx_path, "rb") as pfx_file:
            private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(pfx_file.read(), self.pfx_password.encode() if self.pfx_password else None)
        self.cert_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pem")
        self.key_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pem")
        self.cert_file.write(certificate.public_bytes(Encoding.PEM))
        if additional_certs:
            for cert in additional_certs:
                self.cert_file.write(cert.public_bytes(Encoding.PEM))
        self.cert_file.flush()
        self.key_file.write(private_key.private_bytes(Encoding.PEM, PrivateFormat.TraditionalOpenSSL, NoEncryption()))
        self.key_file.flush()
        ctx.load_cert_chain(certfile=self.cert_file.name, keyfile=self.key_file.name)
        kwargs["ssl_context"] = ctx
        super().init_poolmanager(*args, **kwargs)


class CrmRepository:

    CRM_SOA_URL: str = os.getenv("CRM_SOA_URL", "")
    SOA_CERT_PASSPHRASE: str = os.getenv("SOA_CERT_PASSPHRASE", "")
    session: requests.Session = None

    @classmethod
    def reset_session(cls) -> None:
        if cls.session is not None:
            cls.session.close()
        cls.session = None

    @classmethod
    def get_session(cls) -> requests.Session:
        if cls.session is None:
            cls.session = requests.Session()
            cls.session.mount("https://", Pkcs12Adapter(pfx_path=CrmRepository.resolve_cert_path(), pfx_password=cls.SOA_CERT_PASSPHRASE))
        return cls.session

    @staticmethod
    def resolve_cert_path() -> str:
        env_path = os.getenv("SOA_CERT_PATH", "")
        if env_path:
            return env_path
        if os.getenv("ENVIRONMENT", "development").lower() == "production":
            return os.path.abspath(PROD_CERT_PATH)
        return os.path.abspath(DEV_CERT_PATH)

    @staticmethod
    def is_healthy(flow_id):
        OpenSearchRepository.log_event(status="STARTING", content={"url": CrmRepository.CRM_SOA_URL}, flow_id=flow_id, level="INFO")
        is_healthy = False
        error_message = ""
        try:
            response = CrmRepository.get_session().post(CrmRepository.CRM_SOA_URL, json={}, headers={"Content-Type": "application/json"}, verify=False, timeout=HEALTH_CHECK_TIMEOUT_SECONDS)
            if response.status_code >= 500:
                raise RuntimeError(f"HTTP {response.status_code}")
            is_healthy = True
        except Exception as err:
            error_message = repr(err)
            OpenSearchRepository.log_event(status="ERROR", content={"error": error_message}, flow_id=flow_id, level="ERROR")
        OpenSearchRepository.log_event(status="FINISHED", content={"url": CrmRepository.CRM_SOA_URL, "is_healthy": is_healthy}, flow_id=flow_id, level="INFO")
        return is_healthy, error_message

    @staticmethod
    def send_to_crm(body: dict, flow_id: str) -> dict:
        OpenSearchRepository.log_event(status="STARTING", content={"url": CrmRepository.CRM_SOA_URL, "body": body}, flow_id=flow_id, level="INFO")
        response_data = {}
        last_error = None
        last_response_body = None

        for attempt in range(1, CRM_MAX_RETRIES + 1):
            try:
                response = CrmRepository.get_session().post(CrmRepository.CRM_SOA_URL, json=body, headers={"Content-Type": "application/json"}, verify=False, timeout=120)
                response.raise_for_status()
                response_data = response.json()

                crm_status = response_data.get("Status", False)
                if not crm_status:
                    crm_message = response_data.get("Message", "Unknown CRM error")
                    raise ValueError(f"CRM returned failure status: Status={crm_status}, Message={crm_message}")

                OpenSearchRepository.log_event(status="FINISHED", content={"crm_success": True, "http_status": response.status_code, "response": response_data}, flow_id=flow_id, level="INFO")
                return response_data
            except Exception as err:
                last_error = err
                last_response_body = response.text if hasattr(response, "text") else None
                CrmRepository.reset_session()
                if attempt < CRM_MAX_RETRIES:
                    time.sleep(CRM_BACKOFF_FACTOR * attempt)

        OpenSearchRepository.log_event(status="ERROR", content={"error": repr(last_error), "crm_success": False, "attempts": CRM_MAX_RETRIES, "response": response_data, "response_body": last_response_body}, flow_id=flow_id, level="ERROR")
        OpenSearchRepository.log_event(status="FINISHED", content={"url": CrmRepository.CRM_SOA_URL}, flow_id=flow_id, level="INFO")
        return response_data
