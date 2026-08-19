import os
from splunk_audit_client import pull_audit_logs

SPL_FILTER = 'status=ERROR earliest=-24h latest=now | head 500'

if __name__ == "__main__":
    pull_audit_logs(f'search index={os.getenv("SPLUNK_INDEX")} {SPL_FILTER}')
