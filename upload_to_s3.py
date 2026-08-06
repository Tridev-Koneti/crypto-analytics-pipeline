"""
upload_to_s3.py
----------------
Uploads the newest CSV in the local `data/` folder to your S3 bucket
under a `raw/` prefix. Reads credentials from a local .env file
(never hard-code keys!).

Run with:  python upload_to_s3.py
"""

import os
from pathlib import Path

import boto3
from dotenv import load_dotenv

load_dotenv()  # reads the .env file in this folder

BUCKET = os.environ["S3_BUCKET"]
REGION = os.environ.get("AWS_REGION", "us-east-1")


def newest_csv() -> Path:
    files = sorted(Path("data").glob("crypto_prices_*.csv"))
    if not files:
        raise FileNotFoundError("No CSV found in data/. Run fetch_crypto.py first.")
    return files[-1]


def main() -> None:
    local_file = newest_csv()
    key = f"raw/{local_file.name}"   # where it lands inside the bucket

    s3 = boto3.client(
        "s3",
        region_name=REGION,
        aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"],
    )

    print(f"Uploading {local_file} -> s3://{BUCKET}/{key}")
    s3.upload_file(str(local_file), BUCKET, key)
    print("Done. Check your bucket in the S3 console.")


if __name__ == "__main__":
    main()