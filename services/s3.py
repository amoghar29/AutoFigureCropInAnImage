import boto3
from dotenv import load_dotenv
import os
import uuid
from fastapi import UploadFile
from botocore.exceptions import  ClientError


load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
S3_REGION = os.getenv("S3_REGION", "us-east-1")


# --- S3 Client Initialization ---
def get_s3_client():
    """Initializes and returns a Boto3 S3 client."""
    if not all([AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, S3_BUCKET_NAME]):
        return None
    try:
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=S3_REGION,
        )
        return s3_client
    except Exception as e:
        raise Exception("Failed to initialize S3 client.") from e


# --- S3 Service Class ---
class S3Service:
    def __init__(self, s3_client, bucket_name: str, region: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name
        self.region = region

    async def upload_file_to_s3(self, file: UploadFile) -> str | None:
        if not self.s3_client or not self.bucket_name:
            return None
        try:
            _, extension = os.path.splitext(file.filename)
            object_name = f"uploads/{uuid.uuid4()}{extension}"

            self.s3_client.upload_fileobj(
                file.file,
                self.bucket_name,
                object_name,
                ExtraArgs={
                    "ContentType": file.content_type,
                    # "ACL": "public-read"  # <-- ADD THIS LINE
                },
            )
            file_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{object_name}"
            return file_url
        except ClientError as e:
            return None
        finally:
            await file.close()

    async def upload_bytes_to_s3(
        self, file_bytes: bytes, object_name: str, content_type: str
    ) -> str | None:
        if not self.s3_client or not self.bucket_name:
            return None
        try:
            self.s3_client.put_object(
                Body=file_bytes,
                Bucket=self.bucket_name,
                Key=object_name,
                ContentType=content_type,
            )
            file_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{object_name}"
            return file_url
        except ClientError as e:
            return None


# --- Singleton Instance ---
s3_client_instance = get_s3_client()
s3_service = S3Service(
    s3_client=s3_client_instance, bucket_name=S3_BUCKET_NAME, region=S3_REGION
)
