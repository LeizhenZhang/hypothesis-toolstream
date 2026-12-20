"""Generate and shrink legal offline tool-call stream variations."""

__version__ = "0.1.0"

from .stream import StreamReport, decode_sse, encode_sse, reference_parser, replay, verify_parser

__all__ = [
    "StreamReport",
    "decode_sse",
    "encode_sse",
    "reference_parser",
    "replay",
    "verify_parser",
]
