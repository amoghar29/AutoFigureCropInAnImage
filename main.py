import os
import sys
from fastapi import FastAPI
from router import router as document_router
from dotenv import load_dotenv

# --- Load Environment Variables ---
load_dotenv()


# --- Pre-startup Environment Variable Check ---
def check_env_variables():
    """Checks for required environment variables before starting the app."""
    required_vars = [
        "DOCUMENT_INTELLIGENCE_ENDPOINT",
        "DOCUMENT_INTELLIGENCE_KEY",
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "S3_BUCKET_NAME",
        "S3_REGION",
        "PIXELIXE_KEY",
    ]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(
            f"FATAL ERROR: Missing required environment variables: {', '.join(missing_vars)}"
        )
        sys.exit("Application cannot start due to missing environment variables.")


# --- Create FastAPI App ---
app = FastAPI(
    title="Document Analysis API",
    description="Upload a document, extract content, and crop figures.",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event():
    """Run startup checks."""
    print("Starting up the application...")
    check_env_variables()
    print("Environment variables verified successfully.")


# --- Include Routers ---
app.include_router(document_router, prefix="/api", tags=["documents"])


@app.get("/", tags=["root"])
async def read_root():
    return {"message": "Welcome to the Document Analysis API"}
