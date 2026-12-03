"""dom-check.js と比較ページを、ブラウザで実際に動かして確かめる。

ブラウザ（Edge か Chrome）がなければ skip する。
"""

import json
import re
from pathlib import Path

import pytest
from browser import find_browser, run_in_page

ROOT = Path(__file__).resolve().parent.parent
CREATE = ROOT / "plugins" / "html-report" / "skills" / "create"
DOM_CHECK = (CREATE / "dom-check.js").read_text(encoding="utf-8")
TEMPLATE = (CREATE / "compare-template.html").read_text(encoding="utf-8")

pytestmark = pytest.mark.skipif(find_browser() is None, reason="ブラウザがない")

CSP = (
    "default-src 'none'; img-src data:; font-src data:; style-src 'unsafe-inline'; "
    "script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'"
)


def page(body: str, csp: str | None = CSP) -> str:
    meta = f'<meta http-equiv="Content-Security-Policy" content="{csp}">' if csp else ""
    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8">{meta}</head>'
        f"<body>{body}</body></html>"
    )


def dom_check(html: str, tmp_path: Path) -> dict:
    return run_in_page(html, f"return ({DOM_CHECK})();", tmp_path)


def test_dom_check_安全なページは通る(tmp_path):
    body = (
        '<h1>題</h1><a href="#sec">目次</a><a href="https://example.com/">外</a>'
        '<a href="mailto:a@example.com">m</a>'
        '<img src="data:image/png;base64,AAAA" alt="x">'
        '<svg><use href="#p"/></svg><script>var a = 1;</script>'
    )
    r = dom_check(page(body), tmp_path)
    assert r["violations"] == []
    assert r["protocol"] == "file:"
    assert r["file"] == "page.html"


@pytest.mark.parametrize(
    "body",
    [
        '<a href="javascript:alert(1)">x</a>',
        '<a href="java\tscript:alert(1)">x</a>',
        '<a href=" JavaScript:alert(1)">x</a>',
        '<a href="data:text/html,x">x</a>',
        '<a href="file:///C:/x">x</a>',
        '<img src="https://example.com/a.png">',
        '<img src="//example.com/a.png">',
        '<img src="x.png">',
        '<img src="data:text/html,x">',
        '<link rel="stylesheet" href="https://example.com/a.css">',
        '<iframe src="data:text/html,x"></iframe>',
        "<object></object>",
        "<embed>",
        "<base>",
        '<form action="https://example.com"></form>',
        '<button formaction="https://example.com">x</button>',
        '<p onclick="x()">x</p>',
        '<iframe srcdoc="x"></iframe>',
        "<template><p>x</p></template>",
        "<noscript>x</noscript>",
        '<svg><use href="https://example.com/a.svg#p"/></svg>',
        '<svg><a><animate attributeName="href" to="javascript:alert(1)"/></a></svg>',
        '<svg><animate attributeName="xlink:href" values="#a;https://x.test/"/></svg>',
    ],
)
# meta refresh は、開いた時点でページが移動し、検査の前に外へ出てしまう。
# 検査には使えないので、手順7 の「開く前の確認」（文字列の照合）が止める。
def test_dom_check_危険なものを止める(body, tmp_path):
    r = dom_check(page(body), tmp_path)
    assert r["violations"], body


@pytest.mark.parametrize(
    "html",
    [
        page("x", csp=None),
        page("x", csp=CSP.replace("default-src 'none'", "default-src *")),
        page("x", csp=CSP + "; connect-src *"),
    ],
)
def test_dom_check_CSPが決めた文字列と違えば止める(html, tmp_path):
    assert dom_check(html, tmp_path)["violations"]


def test_dom_check_CSPが2つあれば止める(tmp_path):
    meta = f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
    assert dom_check(page(meta), tmp_path)["violations"]


PLANS = [
    {"name": "案A", "desc": "a", "broken": False, "file": "a.html"},
    {"name": "案B", "desc": "b", "broken": True, "file": "b 2.html"},
]


def compare(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return re.sub(
        r'(<script type="application/json" id="data">).*?(</script>)',
        lambda m: m.group(1) + text + m.group(2),
        TEMPLATE,
        count=1,
        flags=re.S,
    )


def data(**kw) -> dict:
    return {"plans": PLANS, "signature": None, "logo": None, "saveDir": "", **kw}


CLICK = "const $ = (id) => document.getElementById(id);"


def test_比較ページ_タブと案の表示(tmp_path):
    r = run_in_page(
        compare(data()),
        CLICK + "const tabs = [...$('tabs').children].map(b => b.textContent);"
        "$('tabs').children[1].click();"
        "return {tabs, name: $('planName').textContent, broken: !$('broken').hidden,"
        " src: document.querySelector('iframe').getAttribute('src')};",
        tmp_path,
    )
    assert r == {
        "tabs": ["案A", "案B"],
        "name": "案B",
        "broken": True,
        "src": "b%202.html",
    }


def test_比較ページ_保存先が空なら保存できない(tmp_path):
    r = run_in_page(
        compare(data()),
        CLICK + "const empty = $('save').disabled;"
        "$('saveDir').value = ' D:\\\\out ';"
        "$('saveDir').dispatchEvent(new Event('input'));"
        "return {empty, filled: $('save').disabled};",
        tmp_path,
    )
    assert r == {"empty": True, "filled": False}


def test_比較ページ_保存すると決定を置き_拒否で戻る(tmp_path):
    r = run_in_page(
        compare(data(saveDir=" D:\\out ")),
        CLICK + "$('tabs').children[1].click(); $('save').click();"
        "const handoff = window.__handoff; const busy = $('save').disabled;"
        "window.__reject('だめ', {crossDrive: true});"
        "return {handoff, busy, after: window.__handoff === undefined,"
        " enabled: !$('save').disabled, reason: $('reason').textContent,"
        " reasonShown: !$('reasonRow').hidden, cross: !$('crossDriveLabel').hidden};",
        tmp_path,
    )
    assert r["handoff"] == {
        "pick": "案B",
        "signature": False,
        "logo": False,
        "saveDir": "D:\\out",
        "crossDrive": False,
        "redo": None,
    }
    assert r["busy"] is True
    assert r["after"]
    assert r["enabled"]
    assert r["reason"] == "だめ"
    assert r["reasonShown"]
    assert r["cross"]


def test_比較ページ_作り直しは_pickがnullでredoを渡す(tmp_path):
    r = run_in_page(
        compare(data(saveDir="D:\\out")),
        CLICK + "const before = $('redoBtn').disabled;"
        "$('redo').value = ' もっと短く '; $('redo').dispatchEvent(new Event('input'));"
        "$('redoBtn').click(); return {before, handoff: window.__handoff};",
        tmp_path,
    )
    assert r["before"] is True
    assert r["handoff"]["pick"] is None
    assert r["handoff"]["redo"] == "もっと短く"


def test_比較ページ_署名とロゴのチェックが決定に入る(tmp_path):
    d = data(saveDir="D:\\out", signature={"default": True}, logo={"default": False})
    r = run_in_page(
        compare(d),
        CLICK
        + "$('save').click(); const first = window.__handoff; window.__reject('x');"
        "$('signature').checked = false; $('logo').checked = true; $('save').click();"
        "return {first, second: window.__handoff};",
        tmp_path,
    )
    assert (r["first"]["signature"], r["first"]["logo"]) == (True, False)
    assert (r["second"]["signature"], r["second"]["logo"]) == (False, True)


def test_比較ページ_チェックを出さないときは偽になる(tmp_path):
    r = run_in_page(
        compare(data(saveDir="D:\\out")),
        CLICK
        + "$('signature').checked = true; $('save').click(); return window.__handoff;",
        tmp_path,
    )
    assert r["signature"] is False
    assert r["logo"] is False


def test_比較ページ_参照は依頼を置き_setDirが戻す(tmp_path):
    r = run_in_page(
        compare(data(saveDir="D:\\old")),
        CLICK + "$('browse').click(); const request = window.__request;"
        "const during = {browse: $('browse').disabled, save: $('save').disabled};"
        "window.__setDir('E:\\\\new');"
        "return {request, during, gone: window.__request === undefined,"
        " dir: $('saveDir').value, save: $('save').disabled};",
        tmp_path,
    )
    assert r["request"] == {"type": "browse"}
    assert r["during"] == {"browse": True, "save": True}
    assert r["gone"]
    assert r["dir"] == "E:\\new"
    assert r["save"] is False


def test_比較ページ_取り消しでは保存先を変えない(tmp_path):
    r = run_in_page(
        compare(data(saveDir="D:\\old")),
        CLICK
        + "$('browse').click(); window.__setDir(null); return $('saveDir').value;",
        tmp_path,
    )
    assert r == "D:\\old"


def test_比較ページ_案名や理由はHTMLとして解釈しない(tmp_path):
    plans = [
        {"name": "<img src=x>", "desc": "<b>d</b>", "broken": False, "file": "a.html"}
    ]
    r = run_in_page(
        compare(data(plans=plans)),
        CLICK + "window.__reject('<i>r</i>');"
        "return {imgs: document.querySelectorAll('.bar img, #reason img').length,"
        " name: $('planName').textContent, reason: $('reason').textContent,"
        " tags: document.querySelectorAll('.bar b, #reason i').length};",
        tmp_path,
    )
    assert r == {"imgs": 0, "name": "<img src=x>", "reason": "<i>r</i>", "tags": 0}


@pytest.mark.parametrize(
    ("width", "expected"),
    [(900, "% で表示"), (1900, "検証は 1280px")],
)
def test_比較ページ_バッジは枠の幅で変わる(width, expected, tmp_path):
    r = run_in_page(
        compare(data()),
        "await new Promise(r => setTimeout(r, 500));"
        "return document.getElementById('badge').textContent;",
        tmp_path,
        width=width,
    )
    assert expected in r
