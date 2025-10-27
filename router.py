import os
import uuid
import httpx
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from botocore.exceptions import ClientError
from services.azure import analyze_layout
from utils import get_coordinates
from services.s3 import s3_service

logger = logging.getLogger(__name__)

# --- Configuration ---
PIXELIXE_KEY = os.getenv("PIXELIXE_KEY")
MIME_TYPE_TO_EXTENSION = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
}

router = APIRouter()


@router.post("/upload-document/")
async def analyze_from_upload(file: UploadFile = File(...)):
    """
    Accepts a document, uploads it to S3, analyzes it, crops figures,
    and returns all extracted content.
    """
    try:
        # 1. Upload original document to S3
        file_url = await s3_service.upload_file_to_s3(file)
        if not file_url:
            raise HTTPException(
                status_code=503,
                detail="Service Unavailable: Could not upload original file to storage.",
            )

    except ClientError as e:
        logger.error(f"S3 upload failed for original file: {e}")
        raise HTTPException(
            status_code=500, detail="Internal Server Error: Storage operation failed."
        )

    try:
        # 2. Analyze document layout using the S3 URL
        layout_data = await analyze_layout(file_url=file_url)
        figure_data = layout_data.get("figures", [])

        cropped_figure_urls = []

        # 3. Process each figure with Pixelixe if any are found
        if figure_data:
            async with httpx.AsyncClient(timeout=30.0) as client:
                for fig in figure_data:
                    boundingRegions = fig.get("bounding_regions", [])
                    if not boundingRegions:
                        continue

                    coordinates = get_coordinates(boundingRegions[0].get("polygon", []))

                    req_url = (
                        f"https://studio.pixelixe.com/api/crop/v1?"
                        f"apiKey={PIXELIXE_KEY}&width={coordinates['width']}&height={coordinates['height']}"
                        f"&x={coordinates['x']}&y={coordinates['y']}&imageUrl={file_url}"
                    )

                    response = await client.post(req_url)
                    response.raise_for_status()  # Raises HTTPStatusError for 4xx/5xx responses

                    # Upload cropped image bytes to S3
                    object_name = f"figures/{uuid.uuid4()}.png"
                    cropped_url = await s3_service.upload_bytes_to_s3(
                        file_bytes=response.content,
                        object_name=object_name,
                        content_type=response.headers.get("content-type", "image/png"),
                    )
                    if cropped_url:
                        cropped_figure_urls.append(cropped_url)

        # 4. Return all extracted data
        return {
            "original_url": file_url,
            "content": layout_data.get("paragraphs", []),
            "tables": layout_data.get("tables", []),
            "cropped_figures": cropped_figure_urls,
        }

    except httpx.HTTPStatusError as e:
        logger.error(
            f"Error from Pixelixe API: {e.response.status_code} - {e.response.text}"
        )
        raise HTTPException(
            status_code=502, detail=f"Bad Gateway: The image cropping service failed."
        )
    except Exception as e:
        # This catches errors from the Azure service or other unexpected issues
        logger.error(
            f"An unexpected error occurred during analysis or cropping: {e}",
            exc_info=True,
        )
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
