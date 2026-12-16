import json

from qa_json_contract import check_contract
from qa_json_contract.cli import main

CONTRACT = {
    "type": "object",
    "required": ["id", "email"],
    "fields": {
        "id": {"type": "integer", "min": 1},
        "email": {"type": "string", "pattern": r"@example\.com$"},
        "role": {"type": "string", "enum": ["admin", "user"]},
        "tags": {"type": "array", "items": {"type": "string"}},
    },
}
GOOD = {"id": 7, "email": "ada@example.com", "role": "admin", "tags": ["x"]}
BAD = {"id": 0, "email": "ada@other.com", "role": "guest", "tags": [1]}


def test_contract_pass_and_fail():
    assert check_contract(GOOD, CONTRACT)["ok"] is True
    report = check_contract(BAD, CONTRACT)
    paths = {v["path"] for v in report["violations"]}
    assert paths == {"$.id", "$.email", "$.role", "$.tags[0]"}


def test_cli(tmp_path, capsys):
    response = tmp_path / "resp.json"
    contract = tmp_path / "contract.json"
    response.write_text(json.dumps(GOOD))
    contract.write_text(json.dumps(CONTRACT))
    assert main([str(response), "--contract", str(contract), "--json"]) == 0
    response.write_text(json.dumps(BAD))
    assert main([str(response), "--contract", str(contract)]) == 1
