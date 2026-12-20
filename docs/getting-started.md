# Getting started

## Install

```sh
python -m pip install hypothesis-toolstream==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](validation.md) for the interpreters and integrations actually tested.

## Run the first example

```python
from hypothesis_toolstream import reference_parser, verify_parser

calls = [
    {"name": "weather", "arguments": {"city": "北京", "quoted": '"\\'}},
    {"name": "weather", "arguments": {}},
]
report = verify_parser(reference_parser, calls=calls, examples=100, seed=20261220)
assert report.status == "PASS"
print(f"{report.status}: {report.checked} legal cases, protocol {report.protocol}")
```

An executable version is available in `examples/weather.py`.

## Continue

Read the [user guide](guide.md) for the full behavior contract and the [troubleshooting guide](troubleshooting.md) for incomplete or failed outcomes.
