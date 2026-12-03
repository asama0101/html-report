"""「記録」の規則が、3 か所で食い違わないことを確かめる。

- 形の定義: references/generate.md の「記録」の JSON の例（作るときの正）
- 実行時の検査: references/verify.md の「- 記録:」の項目（Claude が読む）
- テストの検査: tests/check_html.py の find_record_problems
"""

import json
import re
from pathlib import Path

from check_html import find_record_problems

REFERENCES = (
    Path(__file__).resolve().parent.parent
    / "plugins/html-report/skills/create/references"
)
# 実行時の検査（verify.md）が触れなくてよい項目。plugin は任意で、形の検査だけが見る。
OPTIONAL_IN_VERIFY = {"plugin"}


def example() -> dict:
    text = (REFERENCES / "generate.md").read_text(encoding="utf-8")
    block = re.search(r"#### 記録.*?```json\n(.*?)```", text, re.S)
    assert block, "generate.md に記録の JSON の例がない"
    return json.loads(block.group(1))


def fill(value):
    """例の空の値を、検査に通る値で埋める。"""
    if isinstance(value, dict):
        return {k: fill(v) for k, v in value.items()}
    if isinstance(value, list):
        return [fill(v) for v in value]
    if isinstance(value, int):
        return value
    return "#000000" if value.startswith("#") else "2026-01-01" if value else "x"


def keys(value) -> set[str]:
    found = set()
    if isinstance(value, dict):
        for k, v in value.items():
            found |= {k} | keys(v)
    elif isinstance(value, list):
        for v in value:
            found |= keys(v)
    return found


def test_generateの記録の例は検査に通る():
    html = (
        '<script type="application/json" id="html-report-record">'
        + json.dumps(fill(example()))
        + "</script>"
    )
    assert find_record_problems(html) == []


def test_generateの記録の項目はverifyの確認に書かれている():
    verify = (REFERENCES / "verify.md").read_text(encoding="utf-8")
    line = next(x for x in verify.splitlines() if x.startswith("- 記録:"))
    missing = [k for k in keys(example()) - OPTIONAL_IN_VERIFY if f"`{k}`" not in line]
    assert missing == []
