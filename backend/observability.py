import re
from pathlib import Path

from dotenv import load_dotenv
from langfuse import Langfuse, observe
from langfuse.types import (
    MaskOtelSpansParams,
    MaskOtelSpansResult,
    OtelSpanPatch,
)

load_dotenv(Path(__file__).with_name(".env"), override=False)

EMAIL_PATTERN = re.compile(
    r"[\w.+%-]+@[\w.-]+\.[A-Za-z]{2,}"
)


# Mask email addresses before exporting traces to Langfuse.
def mask_emails(*, params: MaskOtelSpansParams):
    patches = {}

    for identifier, span in params.spans.items():
        masked = {}

        for key, value in span.attributes.items():
            if isinstance(value, str):
                clean = EMAIL_PATTERN.sub("[REDACTED EMAIL]", value)

                if clean != value:
                    masked[key] = clean

        if masked:
            patches[identifier] = OtelSpanPatch(
                set_attributes=masked
            )

    return MaskOtelSpansResult(span_patches=patches)


# Initialise Langfuse with email masking.
langfuse = Langfuse(mask_otel_spans=mask_emails)