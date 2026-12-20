# hypothesis-toolstream

Use Hypothesis to vary legal argument chunks and interleave parallel synthetic tool calls, then shrink a parser failure without violating the stream constraints.

```python
from hypothesis_toolstream import reference_parser, verify_parser
report = verify_parser(reference_parser, calls=[
    {"name": "weather", "arguments": {"city": "北京"}},
    {"name": "weather", "arguments": {}}
], examples=100, seed=42)
assert report.status == "PASS"
```

The adapter is a trusted, pure `parser(events) -> list[{id, name, arguments}]`. Arguments can be an object or a JSON string. Stateful adapters must instead use `parser_factory=...`, which creates a new callable for every case. Nothing dispatches a tool, contacts an API or runs a model.

Version 0.1 implements one explicitly named profile, `openai-chat-completions-tool-delta/v1`: Chat Completions chunk envelopes with a single choice, index-identified function calls, ID/name/type on each call's first delta, only argument text on its later deltas, and a final `tool_calls` finish chunk. One to four calls are supported. Per-call order is preserved while distinct calls may interleave. Splits occur at Unicode character boundaries; UTF-8 byte transport is a separate test layer. This is not a complete SDK/protocol validator and does not assert coverage of arbitrary provider variants.

Calls receive stable `call_0`, `call_1`, etc. IDs. Comparison checks count, uniqueness, identity, names and JSON semantics. Object key order is irrelevant. Unicode, escapes, empty objects and same-name calls are covered. Failures classify parser errors, lost/duplicate calls, identity problems and argument/name mismatches. Reports retain counts, event count, seed and the legal shrunk event list; Hypothesis shrinking does not prove a globally smallest witness. PASS means no failure was found in the generated examples, not a universal proof. `checked` includes shrinking attempts.

To save a failure, provide `output_dir="reproduction"` and `parser_ref="your_adapter:parse"`. The reference must resolve to the supplied pure parser; factory adapters must first expose an importable pure wrapper. The directory contains `reproduction.json` and `test_regression.py`. Run the generated test offline with pytest; it should fail until the parser is repaired. Export synthetic or reviewed/redacted fixtures only.

`encode_sse(events)` and `decode_sse(byte_chunks)` test the package's UTF-8, LF-framed, data-only SSE profile independently of argument assembly. This helper intentionally rejects incomplete/unsupported frames; it is not a general SSE client. Test byte boundaries separately from semantic event boundaries.

Tests exercise a reference parser, three deliberately defective parsers, fresh state, semantic JSON comparison, byte-at-a-time Unicode transport and an actual exported regression test. No live provider integration is claimed.

Local development release. Licensed under the MIT License. See [LICENSE](LICENSE).

Source: https://github.com/LeizhenZhang/hypothesis-toolstream
