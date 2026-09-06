from logging_audit_client import pull_audit_logs

SQL_QUERY = "SELECT * FROM logs WHERE level = 'ERROR' ORDER BY time DESC LIMIT 500"

if __name__ == "__main__":
    pull_audit_logs(SQL_QUERY)
