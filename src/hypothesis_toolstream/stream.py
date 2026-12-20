"""OpenAI Chat Completions tool delta profile, local synthetic streams only."""

import codecs
import importlib
import json
import math
import random
from dataclasses import asdict, dataclass
from itertools import pairwise
from pathlib import Path

from hypothesis import HealthCheck, Phase, find, settings
from hypothesis import strategies as st
from hypothesis.errors import NoSuchExample

PROTOCOL = "openai-chat-completions-tool-delta/v1"


def _event(tool=None, *, finish=False):
    return {
        "id": "synthetic-completion",
        "object": "chat.completion.chunk",
        "created": 0,
        "model": "synthetic",
        "choices": [
            {
                "index": 0,
                "delta": {} if finish else {"tool_calls": [tool]},
                "finish_reason": "tool_calls" if finish else None,
            }
        ],
    }


def canonical_calls(calls):
    if not 1 <= len(calls) <= 4:
        raise ValueError("Provide one to four synthetic calls")
    output = []
    for index, call in enumerate(calls):
        if (
            not isinstance(call["name"], str)
            or not call["name"]
            or not isinstance(call["arguments"], dict)
        ):
            raise ValueError("Each call needs a name and JSON object arguments")
        # Round-trip rejects non-JSON objects and non-finite numbers.
        arguments = json.loads(json.dumps(call["arguments"], ensure_ascii=False, allow_nan=False))
        output.append({"id": f"call_{index}", "name": call["name"], "arguments": arguments})
    return output


@st.composite
def legal_streams(draw, expected):
    queues = []
    for index, call in enumerate(expected):
        text = json.dumps(call["arguments"], ensure_ascii=False, separators=(",", ":"))
        splits = draw(st.lists(st.booleans(), min_size=len(text) - 1, max_size=len(text) - 1))
        cuts = [0, *(i + 1 for i, cut in enumerate(splits) if cut), len(text)]
        pieces = [text[a:b] for a, b in pairwise(cuts)]
        queue = []
        for position, piece in enumerate(pieces):
            tool = {"index": index, "function": {"arguments": piece}}
            if position == 0:
                tool.update(id=call["id"], type="function")
                tool["function"]["name"] = call["name"]
            queue.append(_event(tool))
        queues.append(queue)
    events = []
    while any(queues):
        active = [i for i, queue in enumerate(queues) if queue]
        index = draw(st.sampled_from(active))
        events.append(queues[index].pop(0))
    return [*events, _event(finish=True)]


def reference_parser(events):
    state = {}
    for event in events:
        for tool in event["choices"][0]["delta"].get("tool_calls", []):
            item = state.setdefault(tool["index"], {"arguments": ""})
            if "id" in tool:
                item.update(id=tool["id"], name=tool["function"]["name"])
            item["arguments"] += tool["function"].get("arguments", "")
    return [
        {"id": item["id"], "name": item["name"], "arguments": json.loads(item["arguments"])}
        for _, item in sorted(state.items())
    ]


def _semantic(value):
    if value is None:
        return ("null",)
    if isinstance(value, bool):
        return ("boolean", value)
    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("Non-finite JSON number")
        return ("number", value)
    if isinstance(value, str):
        return ("string", value)
    if isinstance(value, list):
        return ("array", tuple(_semantic(item) for item in value))
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        return ("object", tuple((key, _semantic(item)) for key, item in sorted(value.items())))
    raise TypeError("Parser arguments must be JSON values")


def replay(parser, events, expected):
    try:
        actual = parser(json.loads(json.dumps(events)))
        if not isinstance(actual, list):
            raise TypeError("Parser must return a list of complete calls")
        count = len(actual)
        ids = [call["id"] for call in actual]
        if count > len(expected) or len(set(ids)) != count:
            category = "duplicate_call"
        elif count < len(expected):
            category = "lost_call"
        elif set(ids) != {call["id"] for call in expected}:
            category = "cross_call_identity"
        else:
            normalized = []
            for call in actual:
                args = call["arguments"]
                normalized.append(
                    {
                        "id": call["id"],
                        "name": call["name"],
                        "arguments": json.loads(args) if isinstance(args, str) else args,
                    }
                )
            category = (
                None
                if _semantic(sorted(normalized, key=lambda c: c["id"]))
                == _semantic(sorted(expected, key=lambda c: c["id"]))
                else "argument_or_name_mismatch"
            )
        return {"category": category, "actual_count": count, "actual": actual}
    except Exception as exc:  # noqa: BLE001 - report a trusted parser's failure as a witness
        return {
            "category": "parser_error",
            "actual_count": None,
            "actual": None,
            "error_type": type(exc).__name__,
        }


@dataclass
class StreamReport:
    status: str
    checked: int
    expected: list
    events: list | None
    last_events: list
    category: str | None
    expected_count: int
    actual_count: int | None
    event_count: int
    seed: int
    protocol: str = PROTOCOL
    shrink_scope: str = "Hypothesis legal strategy shrinking; no global-minimum claim"

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False, allow_nan=False)


def resolve(reference):
    module, separator, name = reference.partition(":")
    if not separator or not name.isidentifier():
        raise ValueError("Reference must be module:top_level_callable")
    return getattr(importlib.import_module(module), name)


def verify_parser(
    parser=None,
    *,
    calls,
    parser_factory=None,
    examples=100,
    seed=0,
    output_dir=None,
    parser_ref=None,
):
    if (parser is None) == (parser_factory is None):
        raise ValueError("Provide one pure parser or parser_factory")
    if not isinstance(examples, int) or examples < 1:
        raise ValueError("examples must be positive")
    if output_dir is not None and (not parser_ref or parser_factory is not None):
        raise ValueError("Export requires an importable pure parser_ref")
    expected, checked, last = canonical_calls(calls), 0, []

    def fails(events):
        nonlocal checked, last
        checked += 1
        last = events
        function = parser_factory() if parser_factory else parser
        return replay(function, events, expected)["category"] is not None

    try:
        events = find(
            legal_streams(expected),
            fails,
            random=random.Random(seed),
            settings=settings(
                max_examples=examples,
                deadline=None,
                database=None,
                phases=(Phase.generate, Phase.shrink),
                suppress_health_check=[HealthCheck.too_slow],
            ),
        )
    except NoSuchExample:
        return StreamReport(
            "PASS", checked, expected, None, last, None, len(expected), None, 0, seed
        )
    result = replay(parser_factory() if parser_factory else parser, events, expected)
    report = StreamReport(
        "FAIL",
        checked,
        expected,
        events,
        last,
        result["category"],
        len(expected),
        result["actual_count"],
        len(events),
        seed,
    )
    if output_dir is not None:
        # Resolve before writing, so invalid references do not create misleading artifacts.
        if resolve(parser_ref) is not parser:
            raise ValueError("parser_ref does not resolve to the supplied parser")
        target = Path(output_dir)
        target.mkdir(parents=True, exist_ok=True)
        data = report.to_dict()
        data["parser_ref"] = parser_ref
        (target / "reproduction.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
        (target / "test_regression.py").write_text("""import json
import math
from itertools import pairwise
from pathlib import Path
from hypothesis_toolstream import replay
from hypothesis_toolstream.stream import resolve

def test_stream_regression():
    data = json.loads(Path(__file__).with_name("reproduction.json").read_text())
    result = replay(resolve(data["parser_ref"]), data["events"], data["expected"])
    assert result["category"] is None, result
""")
    return report


def encode_sse(events):
    return "".join(
        "data: " + json.dumps(event, ensure_ascii=False) + "\n\n" for event in events
    ).encode("utf-8")


def decode_sse(chunks):
    """Decode this package's LF-framed data-only SSE profile, not all SSE variants."""
    decoder, buffer, events = codecs.getincrementaldecoder("utf-8")(), "", []
    for chunk in chunks:
        buffer += decoder.decode(chunk)
        while "\n\n" in buffer:
            frame, buffer = buffer.split("\n\n", 1)
            if not frame.startswith("data: "):
                raise ValueError("Unsupported SSE frame")
            events.append(json.loads(frame[6:]))
    buffer += decoder.decode(b"", final=True)
    if buffer:
        raise ValueError("Incomplete SSE frame")
    return events
