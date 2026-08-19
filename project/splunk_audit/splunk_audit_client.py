import os
import json
import time
from pathlib import Path
from datetime import datetime
import requests
from dotenv import load_dotenv
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv(Path(__file__).parent / ".env")

SPLUNK_AUDIT_MONITOR_URL = os.getenv("SPLUNK_AUDIT_MONITOR_URL").rstrip("/")
SPLUNK_AUDIT_MONITOR_TOKEN = os.getenv("SPLUNK_AUDIT_MONITOR_TOKEN")
AUDIT_LOG_DIR = Path(__file__).parent / "audit_log"


def run_splunk_search(query):
    headers = {"Authorization": f"Bearer {SPLUNK_AUDIT_MONITOR_TOKEN}"}
    create_response = requests.post(SPLUNK_AUDIT_MONITOR_URL, headers=headers, data={"search": query, "output_mode": "json", "exec_mode": "normal"}, verify=False)
    status_url = f"{SPLUNK_AUDIT_MONITOR_URL}/{create_response.json()['sid']}"
    for _ in range(60):
        dispatch_state = requests.get(status_url, headers=headers, params={"output_mode": "json"}, verify=False).json()["entry"][0]["content"]["dispatchState"]
        if dispatch_state == "DONE":
            break
        time.sleep(1)
    return requests.get(f"{status_url}/results", headers=headers, params={"output_mode": "json", "count": 0}, verify=False).json().get("results", [])


def write_audit_file(splunk_logs):
    AUDIT_LOG_DIR.mkdir(exist_ok=True)
    audit_file_path = AUDIT_LOG_DIR / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    audit_file_path.write_text(json.dumps(splunk_logs, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit_file_path


def pull_audit_logs(query):
    print(f"STARTING pull_audit_logs, query: {query}")
    audit_file_path = None
    try:
        audit_file_path = write_audit_file(run_splunk_search(query))
    except Exception as err:
        print(f"ERROR pull_audit_logs, error: {repr(err)}")
    print(f"FINISHED pull_audit_logs, file: {audit_file_path}")
    return audit_file_path
