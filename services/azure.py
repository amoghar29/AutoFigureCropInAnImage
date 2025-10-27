import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import ClientAuthenticationError, HttpResponseError
from azure.ai.documentintelligence.aio import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest

load_dotenv()
# --- Configuration ---
AZURE_DI_ENDPOINT = os.getenv("DOCUMENT_INTELLIGENCE_ENDPOINT")
AZURE_DI_KEY = os.getenv("DOCUMENT_INTELLIGENCE_KEY")

credential = AzureKeyCredential(AZURE_DI_KEY)


def _format_analysis_result(result) -> dict:
    analysis_data = {"paragraphs": [], "tables": [], "figures": []}
    if result.paragraphs:
        for p in result.paragraphs:
            analysis_data["paragraphs"].append(
                {"role": p.role or "text", "content": p.content}
            )
    if result.tables:
        for t in result.tables:
            grid = [["" for _ in range(t.column_count)] for _ in range(t.row_count)]
            for cell in t.cells:
                grid[cell.row_index][cell.column_index] = cell.content
            analysis_data["tables"].append({"rows": grid})
    if result.figures:
        for f in result.figures:
            analysis_data["figures"].append(
                {
                    "bounding_regions": [
                        {"page_number": r.page_number, "polygon": r.polygon}
                        for r in f.bounding_regions
                    ]
                }
            )
    return analysis_data


async def analyze_layout(file_url: str) -> dict:
    """Analyzes a document's layout from a public URL."""
    analysis_request = AnalyzeDocumentRequest(url_source=file_url)

    async with DocumentIntelligenceClient(
        endpoint=AZURE_DI_ENDPOINT, credential=credential
    ) as client:
        try:
            poller = await client.begin_analyze_document(
                "prebuilt-layout", analysis_request
            )
            result = await poller.result()
            return _format_analysis_result(result)

        except ClientAuthenticationError as e:
            raise Exception("Document analysis service authentication failed.") from e

        except HttpResponseError as e:
            # Try to extract the inner error message if available
            inner_message = (
                e.error.innererror.get("message")
                if (
                    hasattr(e, "error")
                    and hasattr(e.error, "innererror")
                    and isinstance(e.error.innererror, dict)
                )
                else e.message
            )
            raise Exception(f"Document analysis failed: {inner_message}") from e

        except Exception as e:
            raise Exception(
                "An unknown error occurred in the document analysis service."
            ) from e
