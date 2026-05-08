from __future__ import annotations

import uuid

import boto3

from app.settings import settings


def get_s3_client():
    return boto3.client(
        "s3",
        region_name=settings.s3_region,
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
    )


def put_pdf_bytes(*, company: str, filename: str, content_type: str | None, data: bytes) -> tuple[str, str]:
    client = get_s3_client()

    key = f"{company.strip().lower().replace(' ', '-')}/{uuid.uuid4()}-{filename}"
    extra_args = {}
    if content_type:
        extra_args["ContentType"] = content_type

    client.put_object(Bucket=settings.s3_bucket_name, Key=key, Body=data, **extra_args)
    return settings.s3_bucket_name, key


def get_object_bytes(*, bucket: str, key: str) -> bytes:
    client = get_s3_client()
    response = client.get_object(Bucket=bucket, Key=key)
    return response["Body"].read()
