"""ブラウザ（Edge か Chrome）をヘッドレスで開き、JS を実行して結果を受け取る。

追加の依存は要らない。`--dump-dom` で出た DOM から、実行結果を読む。
ブラウザが見つからないときは find_browser() が None を返す（テストは skip する）。
"""

import html as html_lib
import json
import re
import subprocess
from pathlib import Path

_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser() -> str | None:
    return next((p for p in _CANDIDATES if Path(p).exists()), None)


def run_in_page(
    html: str, body: str, tmp_path: Path, width: int = 1280, height: int = 800
) -> dict:
    """html を開き、`async () => { body }` を実行して、戻り値（JSON にできる値）を返す。

    html の最後（`</body>` の前）に script を足すので、html の script より後に動く。
    """
    script = (
        "<script>(async () => { try {"
        f"var r = await (async () => {{ {body} }})();"
        "document.documentElement.setAttribute("
        "'data-r', JSON.stringify(r === undefined ? null : r));"
        "} catch (e) { document.documentElement.setAttribute('data-e', String(e)); }"
        "})()</script>"
    )
    page = (
        html.replace("</body>", script + "</body>")
        if "</body>" in html
        else html + script
    )
    path = tmp_path / "page.html"
    path.write_text(page, encoding="utf-8")
    out = subprocess.run(  # noqa: S603
        [
            find_browser(),
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            f"--user-data-dir={tmp_path / 'profile'}",
            f"--window-size={width},{height}",
            "--virtual-time-budget=3000",
            "--dump-dom",
            path.as_uri(),
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        check=False,
    ).stdout
    error = re.search(r'data-e="([^"]*)"', out)
    assert not error, html_lib.unescape(error.group(1))
    found = re.search(r'data-r="([^"]*)"', out)
    assert found, "実行結果が取れなかった: " + out[:300]
    return json.loads(html_lib.unescape(found.group(1)))
