import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "html-report"
TEMPLATE = PLUGIN / "skills/create/compare-template.html"

CSP = (
    "default-src 'none'; frame-src file:; img-src data:; style-src 'unsafe-inline'; "
    "script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'"
)


def read() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def static_html() -> str:
    """script ブロックを除いた、固定の要素の部分。"""
    return re.sub(r"<script.*?</script>", "", read(), flags=re.S)


def test_CSPが決めた文字列と一致する():
    m = re.search(
        r'<meta[^>]*http-equiv="Content-Security-Policy"[^>]*content="([^"]*)"', read()
    )
    assert m
    assert m.group(1) == CSP


def test_外部URLとformと危険な書き方がない():
    text = read()
    for bad in [
        "http://",
        "https://",
        "<form",
        "eval(",
        "new Function",
        "innerHTML",
        "outerHTML",
        "document.write",
        'addEventListener("message"',
        "addEventListener('message'",
        "onmessage",
    ]:
        assert bad not in text, bad


def test_iframeのsandboxはallow_scriptsだけでsrcより先に設定する():
    text = read()
    m = re.search(
        r"""setAttribute\(\s*['"]sandbox['"]\s*,\s*['"]allow-scripts['"]\s*\)""", text
    )
    s = re.search(r"""setAttribute\(\s*['"]src['"]""", text)
    assert m
    assert s
    assert m.start() < s.start()
    for bad in [
        "allow-same-origin",
        "allow-top-navigation",
        "allow-forms",
        "allow-popups",
    ]:
        assert bad not in text, bad


def test_srcはencodeURIComponentで設定する():
    text = read()
    assert re.search(
        r"""setAttribute\(\s*['"]src['"]\s*,[^)]*encodeURIComponent\(""", text
    )


def test_差し込み口はapplication_jsonの1か所():
    text = read()
    assert len(re.findall(r'<script[^>]*type="application/json"', text)) == 1
    assert '<script type="application/json" id="data">' in text


def test___handoffと__rejectを定義する():
    text = read()
    assert "window.__handoff" in text
    assert "window.__reject" in text
    assert "textContent" in text
    assert "innerText" not in text


def test_保存先の欄と表示中の案で保存と作り直すがある():
    text = read()
    for word in [
        "表示中の案で保存",
        "作り直す",
        "crossDrive",
        "redo",
        "saveDir",
        "pick",
        "signature",
        "logo",
    ]:
        assert word in text, word


def test_案が1つだけでも保存と作り直しのボタンがある():
    html = static_html()
    assert re.search(r"<button[^>]*>\s*表示中の案で保存\s*</button>", html)
    assert re.search(r"<button[^>]*>\s*作り直す\s*</button>", html)


def test_iframeの幅は案の幅1280pxにスクロールバーの分を足した1300px():
    text = read()
    assert re.search(r"iframe[^{]*\{[^}]*width:\s*1300px", text)
    assert "var PAGE_W = 1280;" in text
    assert "var FRAME_W = PAGE_W + 20;" in text


def test_ページは画面の高さに収め_プレビュー枠は残りの高さで埋める():
    text = read()
    assert re.search(r"body\s*\{[^}]*(?<![-\w])height:\s*100dvh", text)
    assert re.search(r"\.preview-wrap\s*\{[^}]*flex:\s*1 1 0", text)
    assert re.search(r"\.preview-wrap\s*\{[^}]*min-height:\s*320px", text)


def test_操作欄は画面の下に重ねて置き_ボタンで開閉する():
    text = read()
    assert re.search(r"\.controls\s*\{[^}]*position:\s*fixed", text)
    assert re.search(r'<div class="controls" id="controls" hidden>', text)
    assert 'id="panelToggle"' in text
    assert "function setPanel(open) {" in text
    assert "$('controls').hidden = !open;" in text
    assert "$('panelToggle').addEventListener('click'" in text


def test_保存先が空のときと拒否されたときは操作欄を開く():
    text = read()
    assert re.search(r"window\.__reject = function[^}]*setPanel\(true\)", text)
    assert "setPanel(!$('saveDir').value.trim());" in text


def test_プレビュー枠は画面の幅いっぱいに置く():
    text = read()
    assert re.search(r"\.preview-wrap\s*\{[^}]*margin:\s*0;", text)


def test_プレビュー枠は縮小したiframeをはみ出さず隠す():
    text = read()
    assert re.search(r"\.preview\s*\{[^}]*overflow:\s*hidden", text)
    assert re.search(r"iframe[^{]*\{[^}]*transform-origin:\s*0 0", text)


def test_倍率の上限は1で広いときはiframeを枠の幅まで広げ枠の大きさが変わるたびに計算し直す():
    text = read()
    assert "var s = Math.min(1, boxW / FRAME_W);" in text
    assert "frame.style.width = Math.max(FRAME_W, boxW) + 'px';" in text
    assert "marginLeft" not in text
    assert "frame.style.transform = 'scale(' + s + ')';" in text
    assert "frame.style.height = (boxH / s) + 'px';" in text
    assert "new ResizeObserver(fit).observe($('previewBox'))" in text
    assert "if (boxW <= 0) return;" in text


def test_バッジは倍率を動的に出す():
    text = read()
    assert 'id="badge"' in text
    assert "横にスクロール" not in text
    assert "$('badge').textContent = " in text
    assert "Math.round(s * 100) + '% で表示" in text


def test_操作がタブより前にある():
    html = static_html()
    tabs = html.index('id="tabs"')
    for marker in ['id="signature"', 'id="logo"', 'id="saveDir"']:
        assert html.index(marker) < tabs, marker


def test_保存ボタンは上部のバーに常に出す():
    html = static_html()
    bar = html.index('<div class="bar">')
    wrap = html.index('<div class="preview-wrap">')
    assert bar < html.index('id="save"') < wrap
    controls = html.index('<div class="controls"')
    assert not (controls < html.index('id="save"') < bar)


def test_参照ボタンが依頼を置き_setDirが戻す():
    text = read()
    assert "参照" in text
    assert "window.__request" in text
    assert "window.__setDir" in text
    assert re.search(r"""type:\s*['"]browse['"]""", text)
    body = text[text.index("window.__setDir") :]
    assert ".value" in body
    assert "innerHTML" not in text


def test_保存後はタブを_参照中は作り直しと保存先を無効にする():
    text = read()
    assert "tb[k].disabled = busy" in text
    assert "$('saveDir').disabled = busy || browsing" in text
    assert "$('redoBtn').disabled = busy || browsing" in text
