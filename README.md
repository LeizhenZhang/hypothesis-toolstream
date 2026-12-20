# hypothesis-toolstream

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/hypothesis-toolstream/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/hypothesis-toolstream/main/docs/assets/banner.svg" alt="hypothesis-toolstream: The same calls, across many legal streams.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/hypothesis-toolstream/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/hypothesis-toolstream/) [![Tests](https://github.com/LeizhenZhang/hypothesis-toolstream/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/hypothesis-toolstream/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/hypothesis-toolstream?color=7c3aed)](https://pypi.org/project/hypothesis-toolstream/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/hypothesis-toolstream)](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/hypothesis-toolstream/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/hypothesis-toolstream?style=social)](https://github.com/LeizhenZhang/hypothesis-toolstream/stargazers)

[Documentation](https://leizhenzhang.github.io/hypothesis-toolstream/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/hypothesis-toolstream/guide/) · [API reference](https://leizhenzhang.github.io/hypothesis-toolstream/reference/) · [Examples](https://leizhenzhang.github.io/hypothesis-toolstream/examples/) · [Release history](https://github.com/LeizhenZhang/hypothesis-toolstream/releases)

Generate and shrink legal offline tool-call stream variations.

## What it does

- Generate legal interleavings and argument fragments.
- Compare complete calls by JSON meaning.
- Shrink failures into offline regression examples.

## Install

```sh
python -m pip install hypothesis-toolstream==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/hypothesis-toolstream/validation/) for the interpreters and integrations actually tested.

## Quick start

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

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/hypothesis-toolstream/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/hypothesis-toolstream/main/docs/assets/workflow.svg" alt="hypothesis-toolstream workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/hypothesis-toolstream/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/hypothesis-toolstream/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/hypothesis-toolstream/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/hypothesis-toolstream/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/hypothesis-toolstream/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/hypothesis-toolstream/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/hypothesis-toolstream/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/hypothesis-toolstream/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
