from mangum import Mangum
from server import app
from observability import langfuse
import boto3


asgi_handler = Mangum(app)
s3 = boto3.client("s3")


def handler(event, context):
    try:
        return asgi_handler(event, context)
    finally:
        # Flush pending traces before Lambda freezes.
        try:
            langfuse.flush()
        except Exception as error:
            print("Langfuse flush failed:", type(error).__name__)