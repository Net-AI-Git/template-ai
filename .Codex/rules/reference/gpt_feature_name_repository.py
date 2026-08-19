# --- GPT Input ---
# items_list_text (str):  "1. Code: 10 | Name: <ITEM_NAME> | Definition: <what this item means>\n2. Code: 20 | Name: ..."
# source_text (str):      "<the free-text input the model classifies against the provided items>"
#
# --- GPT Output (json.loads of response.choices[0].message.content) ---
# [{"code": 10, "name": "<exact name from list>", "score": 4}, {"code": 20, "name": "...", "score": 5}]
# Empty when no match: []

import json
import os

import httpx
from dotenv import load_dotenv
from openai import AzureOpenAI

from template_service.repositories.opensearch_repository import OpenSearchRepository

load_dotenv()


class GptFeatureNameRepository:

    client = AzureOpenAI(api_key=os.getenv("AZURE_OPENAI_API_KEY"), api_version=os.getenv("AZURE_OPENAI_API_VERSION"), azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"), http_client=httpx.Client(verify=False))

    @staticmethod
    def run_feature(items_list_text, source_text, flow_id):
        OpenSearchRepository.log_event(status="STARTING", content={"source_length": len(source_text)}, flow_id=flow_id, level="INFO")
        response_text = ""
        try:
            response = GptFeatureNameRepository.client.chat.completions.create(
                model=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
                seed=151,
                top_p=1,
                messages=[
                    {"role": "system",
                     "content": [
                         {
                             "type": "text",
                             "text":
                                 """
                                [INSTRUCTIONS]

                               [DEFINITIONS]
                               - SOURCE: The free-text input provided to the model.
                               - ITEM: A single candidate entry (code, name, definition) the model may select.
                               - PROVIDED_ITEMS: The full list of ITEMS the model must choose from.
                               [/DEFINITIONS]

                              ROLE: You are a strict classifier that selects matching ITEMS from a provided list.

                              TASK:
                              You will be given two inputs: SOURCE - the free text to analyze, PROVIDED_ITEMS - a list of ITEMS each with a numeric code, name, and definition.
                              Your task is to select ALL ITEMS in PROVIDED_ITEMS that are supported by the SOURCE.

                              RULES:
                              - Match ITEMS based on the definition, not the name alone.
                              - You MUST select ONLY from the PROVIDED_ITEMS list. Do NOT invent new ITEMS.
                              - An ITEM MUST be actively supported by the SOURCE, not merely plausible.
                              - There is NO limit on the number of ITEMS you may return — return every ITEM that applies.

                              CONFIDENCE SCORE (integer 1–5):
                                5 = Certain — explicitly and clearly present in the SOURCE
                                4 = High confidence — strong evidence supports this
                                3 = Moderate — some evidence but ambiguous
                                2 = Low — weak or indirect evidence
                                1 = Very low — barely mentioned, speculative

                              RESPONSE FORMAT:
                              - Return ONLY a valid JSON array. No text before or after.
                              - Do NOT wrap the response in markdown code blocks (no ```json or ```).
                              - Each element: {"code": <integer from list>, "name": "<exact name from list>", "score": <integer 1-5>}
                              - If no ITEM applies, return an empty array: []

                              [EXAMPLE 01]
                              SOURCE: "<a source text where item 10 is clearly and explicitly supported>"
                              Answer: [{"code": 10, "name": "<ITEM_NAME_10>", "score": 5}]
                              [/EXAMPLE_01]

                              [EXAMPLE 02]
                              SOURCE: "<a source text where items 20 and 30 have strong but not certain support>"
                              Answer: [{"code": 20, "name": "<ITEM_NAME_20>", "score": 4}, {"code": 30, "name": "<ITEM_NAME_30>", "score": 4}]
                              [/EXAMPLE_02]

                              [EXAMPLE 03]
                              SOURCE: "<a source text mixing one clear item and one only weakly-hinted item>"
                              Answer: [{"code": 10, "name": "<ITEM_NAME_10>", "score": 5}, {"code": 40, "name": "<ITEM_NAME_40>", "score": 2}]
                              [/EXAMPLE_03]

                              [EXAMPLE 04]
                              SOURCE: "<a source text where no provided item applies>"
                              Answer: []
                              [/EXAMPLE_04]

                              [/INSTRUCTIONS]
                                """
                         }
                     ]
                     },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"SOURCE: {source_text}"
                            },
                            {
                                "type": "text",
                                "text": f"PROVIDED_ITEMS: {items_list_text}"
                            }
                        ]
                    }
                ]
            )
            response_text = response.choices[0].message.content
        except Exception as err:
            OpenSearchRepository.log_event(status="ERROR", content={"error": repr(err)}, flow_id=flow_id, level="ERROR")
        OpenSearchRepository.log_event(status="FINISHED", content={"response_length": len(response_text)}, flow_id=flow_id, level="INFO")
        return json.loads(response_text)
