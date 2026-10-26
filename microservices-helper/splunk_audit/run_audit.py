import os
from splunk_audit_client import pull_audit_logs

SPL_FILTER = 'status=ERROR earliest=-24h latest=now | head 500'
RUN_ERRORS_FILTER = '{identifier} earliest={earliest} latest=now | spath | search status=ERROR | head 200'


def audit_run_errors(identifier_key, identifier_value, earliest):
    identifier = f'{identifier_key}="{identifier_value}"' if identifier_key else ""
    return pull_audit_logs(f'search index={os.getenv("SPLUNK_INDEX")} {RUN_ERRORS_FILTER.format(identifier=identifier, earliest=earliest)}')


if __name__ == "__main__":
    pull_audit_logs(f'search index={os.getenv("SPLUNK_INDEX")} {SPL_FILTER}')
