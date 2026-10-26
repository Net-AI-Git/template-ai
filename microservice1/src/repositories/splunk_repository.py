import inspect
import time
import json
import requests
import os
from dotenv import load_dotenv
from ..conts import *
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv()


class SplunkRepository:
    SPLUNK_HEC_URL = os.getenv("SPLUNK_HEC_URL")
    SPLUNK_TOKEN = os.getenv("SPLUNK_TOKEN")
    SPLUNK_INDEX = os.getenv("SPLUNK_INDEX")
    SPLUNK_MONITOR_URL = os.getenv("SPLUNK_MONITOR_URL").rstrip("/")
    SPLUNK_MONITOR_TOKEN = os.getenv("SPLUNK_MONITOR_TOKEN")


    @staticmethod
    def log_event(status, process=None, content=None, flow_id=None, trace_id=None, level=None):
        if process is None:
            process = inspect.stack()[1].function
        event = {"status": status, "process": process, "content": content, "flow_id": flow_id, "trace_id": trace_id, "level": level}
        print(f"STARTING log: {event}")
        headers = {"Authorization": f"Splunk {SplunkRepository.SPLUNK_TOKEN}", "Content-Type": "application/json"}
        payload = {"event": event, "index": SplunkRepository.SPLUNK_INDEX, "sourcetype": SPLUNK_APP_NAME, "time": time.time()}
        try:
            for attempts in range(3):
                response = requests.post(SplunkRepository.SPLUNK_HEC_URL, headers=headers, data=json.dumps(payload, ensure_ascii=False), verify=False, timeout=30)
                if response.status_code == 200:
                    break
                else:
                    time.sleep(2)

            print(f"FINISHED log, response {response.text}")

        except Exception as err:
            response = f"ERROR log_to_splunk, error: {repr(err)} , full error: {err.__cause__}"
            print(f"ERROR log_to_splunk, error: {repr(err)} , full error: {err.__cause__}, event: {event}")

        return response


    @staticmethod
    def publish_metrics(metric, metric_id):
        print(f"STARTING publish_metrics, metric_id: {metric_id}, metric: {metric}")

        metric["metric_id"] = metric_id
        headers = {"Authorization": f"Splunk {SplunkRepository.SPLUNK_TOKEN}", "Content-Type": "application/json"}
        payload = {"event": metric, "index": SplunkRepository.SPLUNK_INDEX, "sourcetype": SPLUNK_APP_NAME, "time": time.time()}
        try:
            response = requests.post(SplunkRepository.SPLUNK_HEC_URL, headers=headers, data=json.dumps(payload, default=str, ensure_ascii=False), verify=False)
            print(f"FINISHED publish_metrics, response {response.text}, event: {metric}")


        except Exception as err:
            response = f"ERROR publish_metrics, error: {repr(err)} , full error: {err.__cause__}"
            print(f"ERROR publish_metrics, error: {repr(err)} , full error: {err.__cause__}, event: {metric}")

        return response


    @staticmethod
    def get_data_from_splunk(query, flow_id):
        SplunkRepository.log_event(status="STARTING", content=query, flow_id=flow_id, level="INFO")
        splunk_logs = []
        try:
            headers = {"Authorization": f"Bearer {SplunkRepository.SPLUNK_MONITOR_TOKEN}"}
            data = {"search": query, "output_mode": "json", "exec_mode": "normal"}
            create_response = requests.post(SplunkRepository.SPLUNK_MONITOR_URL, headers=headers, data=data, verify=False)
            sid = create_response.json()["sid"]
            status_url = f"{SplunkRepository.SPLUNK_MONITOR_URL}/{sid}"
            for _ in range(60):
                state = requests.get(status_url, headers=headers, params={"output_mode": "json"}, verify=False).json()["entry"][0]["content"]["dispatchState"]
                if state == "DONE":
                    break
                time.sleep(1)
            results_url = f"{status_url}/results"
            splunk_logs = requests.get(results_url, headers=headers, params={"output_mode": "json", "count": 0}, verify=False).json().get("results", [])
        except Exception as err:
            SplunkRepository.log_event(status="ERROR", content={"error": repr(err), "full_error": err.__cause__}, flow_id=flow_id, level="ERROR")
        SplunkRepository.log_event(status="FINISHED", content={"splunk_logs_retrieved": bool(splunk_logs)}, flow_id=flow_id, level="INFO")
        return splunk_logs


