import importlib.util
import json

import pytest

from hypothesis_toolstream import decode_sse, encode_sse, reference_parser, replay, verify_parser

CALLS = [
    {"name": "weather", "arguments": {"city": "北京", "quote": '"\\\n'}},
    {"name": "weather", "arguments": {}},
]


def test_reference_preserves_legal_variations_and_transport():
    report = verify_parser(reference_parser, calls=CALLS, examples=100, seed=42)
    assert report.status == "PASS" and report.checked >= 100
    events = report.last_events
    wire = encode_sse(events)
    assert decode_sse([wire[i : i + 1] for i in range(len(wire))]) == events
    assert replay(reference_parser, events, report.expected)["category"] is None
    for index in range(2):
        chunks = [
            t
            for e in events
            for t in e["choices"][0].get("delta", {}).get("tool_calls", [])
            if t["index"] == index
        ]
        assert "id" in chunks[0]
        assert all("id" not in part and "name" not in part["function"] for part in chunks[1:])


def lose_delta(events):
    changed = json.loads(json.dumps(events))
    for event in changed:
        for tool in event["choices"][0].get("delta", {}).get("tool_calls", []):
            if "id" not in tool:
                tool["function"]["arguments"] = ""
    return reference_parser(changed)


def merge_calls(events):
    changed = json.loads(json.dumps(events))
    for event in changed:
        for tool in event["choices"][0].get("delta", {}).get("tool_calls", []):
            tool["index"] = 0
    return reference_parser(changed)


def duplicate_calls(events):
    calls = reference_parser(events)
    return calls + calls[:1]


@pytest.mark.parametrize("parser", [lose_delta, merge_calls, duplicate_calls])
def test_three_real_defects_shrink_legally(parser):
    report = verify_parser(parser, calls=CALLS, examples=100, seed=7)
    assert report.status == "FAIL" and report.category
    assert len(report.events) == report.event_count
    assert replay(parser, report.events, report.expected)["category"] is not None
    assert replay(reference_parser, report.events, report.expected)["category"] is None


def test_offline_export_replays_bug(tmp_path):
    report = verify_parser(
        duplicate_calls,
        calls=CALLS,
        examples=20,
        seed=2,
        output_dir=tmp_path,
        parser_ref="test_stream:duplicate_calls",
    )
    data = json.loads((tmp_path / "reproduction.json").read_text())
    assert data["category"] == "duplicate_call"
    spec = importlib.util.spec_from_file_location("generated", tmp_path / "test_regression.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with pytest.raises(AssertionError):
        module.test_stream_regression()
    assert report.expected_count == 2 and report.actual_count == 3


def test_factory_is_fresh_for_each_case():
    identities = []

    def factory():
        buffer = []
        identities.append(buffer)
        return lambda events: reference_parser(buffer + events)

    report = verify_parser(calls=CALLS, parser_factory=factory, examples=20)
    assert report.status == "PASS" and len(identities) == report.checked
    assert len({id(x) for x in identities}) == len(identities)


def test_key_order_is_semantic():
    def reordered(events):
        calls = reference_parser(events)
        for call in calls:
            call["arguments"] = json.dumps(call["arguments"], sort_keys=True)
        return calls

    assert verify_parser(reordered, calls=CALLS, examples=30).status == "PASS"
    with pytest.raises(ValueError):
        decode_sse([b"data: {}"])


def test_boolean_and_number_arguments_are_distinct():
    def broken(events):
        calls = reference_parser(events)
        calls[0]["arguments"]["enabled"] = 1
        return calls

    report = verify_parser(
        broken, calls=[{"name": "synthetic", "arguments": {"enabled": True}}], examples=10
    )
    assert report.status == "FAIL" and report.category == "argument_or_name_mismatch"


def test_equivalent_json_numbers_are_not_a_difference():
    def equivalent(events):
        calls = reference_parser(events)
        calls[0]["arguments"]["number"] = 1.0
        return calls

    assert (
        verify_parser(
            equivalent, calls=[{"name": "synthetic", "arguments": {"number": 1}}], examples=10
        ).status
        == "PASS"
    )
