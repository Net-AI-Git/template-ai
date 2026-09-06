from ..repositories.logging_repository import LoggingRepository


def run_example_feature(task_data, flow_id):
    LoggingRepository.log_event(status="STARTING", content=task_data, flow_id=flow_id)
    feature_result = ""
    try:
        feature_result = task_data["content"]
    except Exception as err:
        LoggingRepository.log_event(status="ERROR", content={"error": repr(err), "task_data": task_data}, flow_id=flow_id)
    LoggingRepository.log_event(status="FINISHED", content=task_data, flow_id=flow_id)
    return feature_result
