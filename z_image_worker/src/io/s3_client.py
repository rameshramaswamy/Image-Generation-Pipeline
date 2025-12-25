import boto3
import os
import uuid
from io import BytesIO
from PIL import Image

import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests
from botocore.exceptions import ClientError, ConnectTimeoutError

logger = logging.getLogger("WorkerIO")

class S3Manager:
    def __init__(self):
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            endpoint_url=os.getenv("S3_ENDPOINT_URL") # Support for R2/Backblaze
        )
        self.bucket = os.getenv("S3_BUCKET_NAME")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.RequestException, ConnectTimeoutError, ClientError)),
        reraise=True
    )
    def download_image(self, url_or_path: str) -> Image.Image:
        """Downloads image with exponential backoff retry logic."""
        logger.info(f"Attempting download: {url_or_path}")
        if url_or_path.startswith("http"):
            response = requests.get(url_or_path, timeout=15)
            response.raise_for_status()
            return Image.open(BytesIO(response.content)).convert("RGB")
        
        # S3 Logic
        buffer = BytesIO()
        self.s3.download_fileobj(self.bucket, url_or_path, buffer)
        buffer.seek(0)
        return Image.open(buffer).convert("RGB")

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=4, max=20),
        reraise=True
    )
    def upload_image(self, image: Image.Image, extension="png") -> str:
        """Uploads PIL image to S3 and returns the URL."""
        file_name = f"outputs/{uuid.uuid4()}.{extension}"
        buffer = BytesIO()
        image.save(buffer, format="WEBP", quality=95, lossless=False)
        buffer.seek(0)
        
        self.s3.upload_fileobj(buffer, self.bucket, file_name)
        return f"{os.getenv('CDN_BASE_URL', '')}/{file_name}"
    
    def validate_image_header(self, image: Image.Image):
        """OPTIMIZATION: Pre-flight check before passing to GPU."""
        max_pixels = 1024 * 1024 * 4 # 4MP Limit for Z-Image-Turbo
        width, height = image.size
        if (width * height) > max_pixels:
            raise ValueError(f"Image resolution {width}x{height} exceeds production safety limits.")
        return image