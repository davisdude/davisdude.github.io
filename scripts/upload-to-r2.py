#!/usr/bin/env python3

import mimetypes
import json
from pathlib import Path

import boto3
import click


@click.command()
@click.option("--account-id", envvar="R2_ACCOUNT_ID", type=str)
@click.option("--bucket", envvar="R2_BUCKET", type=str)
@click.option("--access-key-id", envvar="R2_ACCESS_KEY_ID", type=str)
@click.option("--secret-access-key", envvar="R2_SECRET_ACCESS_KEY", type=str)
@click.option("--public-domain-url", envvar="R2_PUBLIC_DOMAIN_URL", type=str)
@click.option("--output-json", default="blog/images.json", type=click.Path(dir_okay=False, writable=True))
@click.argument("images", type=click.Path(exists=True, dir_okay=False), nargs=-1)
def upload(
    account_id: str,
    bucket: str,
    access_key_id: str,
    secret_access_key: str,
    public_domain_url: str,
    output_json,
    images: list[str]
):
    base_url = f"https://{account_id}.r2.cloudflarestorage.com/"
    s3 = boto3.client(
        "s3",
        endpoint_url=base_url,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        region_name="auto",
    )
    try:
        with open(output_json, "r") as f:
            content = json.load(f)
    except json.decoder.JSONDecodeError:
        content = {}

    for image in images:
        if image in content:
            print(f"Skipping {image}")
            continue

        image_path = Path(image)
        content_type, _ = mimetypes.guess_type(image_path)
        if not content_type or not content_type.startswith("image/"):
            continue

        key = ("-").join(image_path.parts)

        print(f"Uploading {image}")
        s3.upload_file(image, bucket, key, ExtraArgs={"ContentType": content_type})
        content[image] = f"{public_domain_url}/{key}"

    with open(output_json, "w") as f:
        data = dict(sorted(content.items()))
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    upload()
