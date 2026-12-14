import os
import logging
import boto3
import pandas as pd

from io import BytesIO
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables
BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


def read_books_from_s3():

    try:

        bucket_name = os.getenv("S3_BUCKET")
        file_key = os.getenv("S3_KEY")
        region = os.getenv("AWS_DEFAULT_REGION")

        if not bucket_name or not file_key:
            raise ValueError("S3 configuration is missing")

        s3 = boto3.client(
            "s3",
            region_name=region
        )

        response = s3.get_object(
            Bucket=bucket_name,
            Key=file_key
        )

        with response["Body"] as body:

            df = pd.read_parquet(
                BytesIO(body.read()),
                engine="pyarrow"
            )

        # Convert array columns to Python lists
        list_columns = [
            "genres",
            "author_names",
            "author_ids",
            "languages"
        ]

        for column in list_columns:

            if column in df.columns:

                df[column] = df[column].apply(
                    lambda value: list(value)
                    if isinstance(value, (list, tuple))
                    or hasattr(value, "tolist")
                    else []
                )

        logger.info(
            "Successfully loaded %s records from S3",
            len(df)
        )

        return df

    except Exception as e:

        logger.exception("Failed to read data from S3")

        raise