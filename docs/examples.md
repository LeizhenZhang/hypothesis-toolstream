# Examples

## `weather.py`

[Source](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/examples/weather.py)

```sh
python examples/weather.py
```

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
