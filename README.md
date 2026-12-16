# qa-json-contract

Consumer-driven JSON response contract matcher supporting type/regex/enum/range/subset expectations with path-level violations. Written in Python for property testing, fuzzing, and load simulation, it runs locally and its test suite is fully testable offline.

## Problem

Provider shapes drift from consumer expectations. This matcher checks a response against a declarative contract and reports every violation with its JSON path.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a response (passes):

```bash
qa-json-contract response.json --contract contract.json --json
```

3. Expect exit 1 on violation:

```bash
qa-json-contract bad.json --contract contract.json
```

## Architecture

Expectations compose: `type` (incl. integer), `pattern`, `enum`, `min/max`, `minLength`, object `required`/`fields` subsets, and array `items`. Matching recurses and accumulates violations rather than stopping at the first.

## Usage

```python
from qa_json_contract import check_contract

report = check_contract(response, contract)
print(report["violations"])
```

CLI flags: positional `response`, required `--contract PATH`, and `--json`. Exit `1` on violations.

## License

Apache-2.0. See [LICENSE](LICENSE).
