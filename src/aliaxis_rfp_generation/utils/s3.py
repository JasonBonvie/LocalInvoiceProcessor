"""
S3 utility module for reading files from S3.
Uses AWS credentials from environment variables: ACCESS_KEY, SECRET_ACCESSKEY, REGION.
"""

import os
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError


def get_s3_client():
    """
    Creates and returns a boto3 S3 client using credentials from environment variables.

    Required environment variables:
        - ACCESS_KEY: AWS access key ID
        - SECRET_ACCESSKEY: AWS secret access key
        - REGION: AWS region (e.g., 'us-west-2')

    Returns:
        boto3.client: S3 client instance

    Raises:
        ValueError: If required environment variables are not set
    """
    access_key = os.environ.get("ACCESS_KEY")
    secret_key = os.environ.get("SECRET_ACCESSKEY")
    region = os.environ.get("REGION")

    if not all([access_key, secret_key, region]):
        raise ValueError(
            "AWS credentials not set. Please set ACCESS_KEY, SECRET_ACCESSKEY, and REGION environment variables."
        )

    s3_client = boto3.client(
        "s3",
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
        config=Config(retries={"max_attempts": 3, "mode": "standard"}),
    )

    return s3_client


def parse_s3_uri(s3_uri: str) -> tuple[str, str]:
    """
    Parse an S3 URI into bucket name and key.

    Args:
        s3_uri: S3 URI in format 's3://bucket-name/path/to/file'

    Returns:
        tuple: (bucket_name, key)
    """
    if not s3_uri.startswith("s3://"):
        raise ValueError(f"Invalid S3 URI format: {s3_uri}. Must start with 's3://'")

    parts = s3_uri.replace("s3://", "").split("/", 1)
    bucket = parts[0]
    key = parts[1] if len(parts) > 1 else ""

    return bucket, key


def read_s3_file(s3_uri: str) -> str:
    """
    Read a text file from S3 and return its content as a string.

    Args:
        s3_uri: S3 URI in format 's3://bucket-name/path/to/file'

    Returns:
        str: Content of the file decoded as UTF-8

    Raises:
        ClientError: If file doesn't exist or access is denied
        ValueError: If credentials are not set or URI is invalid
    """
    s3_client = get_s3_client()
    bucket_name, key = parse_s3_uri(s3_uri)

    try:
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response["Body"].read().decode("utf-8")
        return content
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code == "404":
            raise FileNotFoundError(f"S3 file not found: {s3_uri}") from e
        elif error_code == "403":
            raise PermissionError(f"Access denied to S3 file: {s3_uri}") from e
        else:
            raise


def download_s3_file(s3_uri: str, local_dir: str = "/tmp") -> str:
    """
    Download a binary file from S3 to a local directory.

    This function downloads files in binary mode (suitable for PDFs, images, etc.)
    and saves them to the specified local directory, creating it if needed.

    Args:
        s3_uri: S3 URI in format 's3://bucket-name/path/to/file'
        local_dir: Local directory to save the file (defaults to '/tmp')

    Returns:
        str: Path to the downloaded file

    Raises:
        ClientError: If file doesn't exist or access is denied
        ValueError: If credentials are not set or URI is invalid
    """
    s3_client = get_s3_client()
    bucket_name, key = parse_s3_uri(s3_uri)

    # Create local directory if it doesn't exist
    local_path = Path(local_dir)
    local_path.mkdir(parents=True, exist_ok=True)

    # Extract filename from S3 key and create full local path
    filename = Path(key).name
    local_file_path = local_path / filename

    try:
        print(f"📥 Downloading {s3_uri} to {local_file_path}")
        s3_client.download_file(bucket_name, key, str(local_file_path))
        print(f"✓ Successfully downloaded to {local_file_path}")
        return str(local_file_path)
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code == "404":
            raise FileNotFoundError(f"S3 file not found: {s3_uri}") from e
        elif error_code == "403":
            raise PermissionError(f"Access denied to S3 file: {s3_uri}") from e
        else:
            raise
