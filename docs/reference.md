# API and CLI reference

The import package is `hypothesis_toolstream`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from hypothesis_toolstream import StreamReport, decode_sse, encode_sse, reference_parser, replay, verify_parser
```

## `StreamReport`

| Field | Annotation |
|---|---|
| `status` | `str` |
| `checked` | `int` |
| `expected` | `list` |
| `events` | `list \| None` |
| `last_events` | `list` |
| `category` | `str \| None` |
| `expected_count` | `int` |
| `actual_count` | `int \| None` |
| `event_count` | `int` |
| `seed` | `int` |
| `protocol` | `str` |
| `shrink_scope` | `str` |

Public methods and properties: `to_dict`, `to_json`.

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## `decode_sse`

```python
decode_sse(chunks)
```

Decode this package's LF-framed data-only SSE profile, not all SSE variants.

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## `encode_sse`

```python
encode_sse(events)
```

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## `reference_parser`

```python
reference_parser(events)
```

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## `replay`

```python
replay(parser, events, expected)
```

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## `verify_parser`

```python
verify_parser(parser=None, *, calls, parser_factory=None, examples=100, seed=0, output_dir=None, parser_ref=None)
```

[Implementation source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)

## Implementation modules

- [`hypothesis_toolstream.__init__`](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/__init__.py)
- [`hypothesis_toolstream.stream`](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/src/hypothesis_toolstream/stream.py)
