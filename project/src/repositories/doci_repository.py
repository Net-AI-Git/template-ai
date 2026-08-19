import os

from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest

from .opensearch_repository import OpenSearchRepository


class DocumentIntelligenceRepository:

    client = DocumentIntelligenceClient(endpoint=os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"), credential=AzureKeyCredential(os.getenv("AZURE_DOCUMENT_INTELLIGENCE_API_KEY")))

    @staticmethod
    def extract_content_from_file(task_data, flow_id):
        OpenSearchRepository.log_event(status="STARTING", content=task_data, flow_id=flow_id)
        extracted_content = ""
        try:
            base64_file = task_data["base64_content"]
            model_id = task_data.get("model_id", "prebuilt-layout")
            poller = DocumentIntelligenceRepository.client.begin_analyze_document(model_id=model_id, body=AnalyzeDocumentRequest(bytes_source=base64_file), pages=None, locale="he", string_index_type=None, features=None, query_fields=None, output_content_format="markdown")
            extracted_content = poller.result().content
        except Exception as err:
            OpenSearchRepository.log_event(status="ERROR", content={"error": repr(err), "task_data": task_data}, flow_id=flow_id)
        OpenSearchRepository.log_event(status="FINISHED", content=task_data, flow_id=flow_id)
        return extracted_content
