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


def upload_s3_file(local_file_path: str, s3_uri: str) -> str:
    """
    Upload a file from local filesystem to S3.

    Args:
        local_file_path: Path to the local file to upload
        s3_uri: Target S3 URI in format 's3://bucket-name/path/to/file'

    Returns:
        str: The S3 URI where the file was uploaded

    Raises:
        FileNotFoundError: If local file doesn't exist
        ClientError: If upload fails or access is denied
        ValueError: If credentials are not set or URI is invalid
    """
    # Validate local file exists
    local_path = Path(local_file_path)
    if not local_path.exists():
        raise FileNotFoundError(f"Local file not found: {local_file_path}")

    s3_client = get_s3_client()
    bucket_name, key = parse_s3_uri(s3_uri)

    try:
        print(f"📤 Uploading {local_file_path} to {s3_uri}")
        s3_client.upload_file(str(local_path), bucket_name, key)
        print(f"✓ Successfully uploaded to {s3_uri}")
        return s3_uri
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code == "403":
            raise PermissionError(f"Access denied when uploading to S3: {s3_uri}") from e
        else:
            raise


def generate_processed_s3_uri(original_s3_uri: str, suffix: str = "_processed", extension: str = ".xlsx") -> str:
    """
    Generate a processed file S3 URI from an original URI.

    Takes an original S3 URI and generates a new URI by:
    1. Removing the original file extension
    2. Adding a suffix (default: "_processed")
    3. Adding a new extension (default: ".xlsx")

    Args:
        original_s3_uri: Original S3 URI (e.g., 's3://bucket/path/file.pdf')
        suffix: Suffix to add before extension (default: '_processed')
        extension: New file extension (default: '.xlsx')

    Returns:
        str: Processed S3 URI (e.g., 's3://bucket/path/file_processed.xlsx')

    Example:
        >>> generate_processed_s3_uri('s3://bucket/rfp/doc.pdf')
        's3://bucket/rfp/doc_processed.xlsx'
    """
    bucket_name, key = parse_s3_uri(original_s3_uri)

    # Remove extension from original key
    key_path = Path(key)
    base_name = key_path.stem  # filename without extension
    parent_dir = key_path.parent

    # Build new key with suffix and extension
    new_filename = f"{base_name}{suffix}{extension}"
    new_key = str(parent_dir / new_filename) if parent_dir.name else new_filename

    # Construct new S3 URI
    new_s3_uri = f"s3://{bucket_name}/{new_key}"

    return new_s3_uri
