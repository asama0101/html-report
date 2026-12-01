状態: 完了

# 比較ページのプレビュー全体表示 実装計画

> **実装する人へ:** superpowers:subagent-driven-development（推奨）または superpowers:executing-plans で、タスクごとに実装する。手順は `- [ ]` で追う。

**Goal:** 比較ページのプレビューを、ウィンドウの大きさに追従させ、1280px 幅の案を横スクロールなしで全幅表示する。

**Architecture:** プレビュー枠の高さを `100dvh` にし、iframe（幅 1280px のまま）を `transform: scale` で枠の幅に縮小する。倍率はウィンドウの `resize` のたびに JS で計算し直し、バッジに出す。操作欄・案の読み込み・`__handoff` などの仕組みは変えない。

**Tech Stack:** 単一の HTML（CSS・素の JS）、pytest（正規表現による静的な検査）、ruff、Playwright MCP（実機の確認）。

**Spec:** `C:/Users/sioay/AppData/Local/Temp/claude/84fcb360b4a88785/880fd98b-a95f-4cdb-bc8d-435864542388/scratchpad/grill-spec-draft/2026-12-01-compare-page-view-design.md`（合意した SPEC の下書き。コミット前の Hook を避けて退避した。実装時は、ここを `docs/spec/compare-page.md` に統合して、退避先のファイルを削除する）

## Global Constraints

- 変えるのは `plugins/html-report/skills/create/compare-template.html` の CSS・スクリプト・バッジの文言だけ。操作欄の配置、署名・ロゴ・保存先・参照・保存・作り直しの挙動、`window.__handoff`・`__request`・`__setDir`・`__reject` の仕様、`references/select.md` は変えない。
- 案の幅は `1280px`。倍率は「枠の幅 ÷ 1280」、**上限 1（拡大しない）、下限なし**。
- プレビュー枠の高さは `100dvh`、最小 `320px`。操作欄は、いまのとおりプレビューの上に置く。
- iframe の高さは「枠の高さ ÷ 倍率」。案が縦に長いときは、iframe 内の縦スクロールを残す。
- バッジは、倍率を動的に出す。書式: `プレビュー（案の幅 1280px を 62% で表示）`（`62` は倍率の百分率を四捨五入した整数）。
- CSP（`style-src 'unsafe-inline'`）と、`innerHTML` を使わない規則（`textContent` で書く）を守る。
- テストの規則: `PYTHONUTF8=1 .venv/Scripts/python -m pytest -ra`、`-m ruff check .`、`-m ruff format --check .` が通る。
- ブランチは `feat/compare-preview-fit`（作成済み）。コミットは Conventional Commits（type は英語、説明は日本語）。コミット・push・PR は、利用者の指示があるときに行う。マージは利用者が行う。

## Review Focus

- ウィンドウを極端に狭くする（例: 400×600）: 倍率が小さくなっても、枠に横スクロールが出ず、iframe の高さが有限の値になる。
- 枠の幅が 0（ウィンドウが最小化・非表示）: 倍率が 0 や `Infinity` にならず、高さが `NaN` にならない。
- 案が 1 つだけ、または 0 件（`plans: []`）: 例外が出ず、バッジの更新も止まらない。
- タブを切り替える: 倍率と枠の高さが変わらない。
- 案の高さが枠より長い: iframe の内側で縦にスクロールでき、枠の外にはみ出さない。

---

### Task 1: プレビューの縮小表示（テンプレート）

**Files:**
- Modify: `plugins/html-report/skills/create/compare-template.html`（CSS の `.preview-wrap`・`.preview`・`iframe`・`.badge`、バッジの要素、スクリプト）
- Test: `tests/test_compare_template.py`

**Interfaces:**
- Produces: スクリプトの IIFE 内に `function fit(): void`。`$('previewBox')` の `clientWidth`・`clientHeight` から倍率 `s = Math.min(1, boxW / 1280)` を求め、`frame.style.transform = 'scale(' + s + ')'`、`frame.style.height = (boxH / s) + 'px'`、`$('badge').textContent` を更新する。`boxW` が 0 以下のときは何もしない。`window.addEventListener('resize', fit)` と、末尾の `show(0); refresh();` の直後の呼び出しで動く。
- Produces: バッジの要素 `<div class="badge" id="badge">`。

- [ ] **Step 1: 失敗するテストを書く** — `tests/test_compare_template.py` に追加する。
  - `test_プレビュー枠の高さは100dvhで最小320px`: `re.search(r"\.preview-wrap\s*\{[^}]*height:\s*100dvh", text)` と `re.search(r"\.preview-wrap\s*\{[^}]*min-height:\s*320px", text)` が真。
  - `test_プレビュー枠は縮小したiframeをはみ出さず隠す`: `re.search(r"\.preview\s*\{[^}]*overflow:\s*hidden", text)` と `re.search(r"iframe[^{]*\{[^}]*transform-origin:\s*0 0", text)` が真。
  - `test_倍率の上限は1でresizeのたびに計算し直す`: `"Math.min(1," in text`、`"'scale(' +" in text`、`"addEventListener('resize', fit)" in text`、`"boxW <= 0" in text`。
  - `test_バッジは倍率を動的に出す`: `'id="badge"' in text`、`"横にスクロール" not in text`、`"を ' + " in text`（倍率の連結）、`"% で表示" in text`。
- [ ] **Step 2: 失敗を確かめる** — `PYTHONUTF8=1 .venv/Scripts/python -m pytest tests/test_compare_template.py -ra`。期待: 追加した 4 件が FAIL、既存は PASS。赤の出力を控える。
- [ ] **Step 3: CSS を直す** — `compare-template.html`。
  - `.preview-wrap`: `flex: 1; min-height: 320px;` を `flex: none; height: 100vh; height: 100dvh; min-height: 320px;` に直す（ほかの宣言は残す）。
  - `.preview`: `overflow: auto;` を `overflow: hidden;` に直す。
  - `iframe`: `transform-origin: 0 0;` を足す（`width: 1280px` は残す。既存の `test_iframeのスタイルに幅1280pxがある` を通すため）。
  - バッジの要素を `<div class="badge" id="badge">プレビュー（案の幅 1280px を 100% で表示）</div>` にする。
- [ ] **Step 4: `fit` を実装する** — IIFE の中、`var $ = ...` と `frame` の作成のあとに `var PAGE_W = 1280;` と `function fit()` を足す（Interfaces のとおり）。バッジの書式は `'プレビュー（案の幅 ' + PAGE_W + 'px を ' + Math.round(s * 100) + '% で表示）'`。`window.addEventListener('resize', fit);` を、`$('redo').addEventListener('input', refresh);` の近くに足し、末尾の `show(0); refresh();` のあとに `fit();` を足す。
- [ ] **Step 5: 自動テストを通す** — `PYTHONUTF8=1 .venv/Scripts/python -m pytest -ra`、`.venv/Scripts/python -m ruff check .`、`.venv/Scripts/python -m ruff format --check .`。期待: すべて PASS。
- [ ] **Step 6: 実機で確かめる（Playwright MCP）** — 作業用に、スクラッチパッドへ `compare.html`（テンプレートの `<script type="application/json" id="data">` の中身だけを、`{"plans":[{"name":"案A","desc":"確認用","broken":false,"file":"a.html"},{"name":"案B","desc":"確認用","broken":false,"file":"b.html"}],"signature":null,"logo":null,"saveDir":""}` に差し替えたもの）と、同じフォルダに `a.html`・`b.html`（`<body style="margin:0;width:1280px;height:2400px;background:linear-gradient(#cde,#fed)">`）を置く。`browser_navigate` で `file://` を開き、`browser_resize` で 1280×720、1600×1000、900×700、400×600 にして、そのつど次を `browser_evaluate` で読む。
  `() => { const b = document.getElementById('previewBox'), f = b.firstChild; return { s: Math.min(1, b.clientWidth / 1280), badge: document.getElementById('badge').textContent, fw: f.getBoundingClientRect().width, bw: b.clientWidth, sw: b.scrollWidth, fh: parseFloat(f.style.height), bh: b.clientHeight, wrapH: document.querySelector('.preview-wrap').offsetHeight, vh: innerHeight }; }`
  期待: 各サイズで `fw ≤ bw + 0.5`、`sw === bw`、`wrapH === Math.max(vh, 320)`、`fh ≈ bh / s`（有限の数）、バッジの数字が `Math.round(s * 100)`。1600×1000 では `s === 1` で、バッジは `100%`。タブ「案B」を押しても、同じ値。`browser_console_messages` にエラーがないこと。`plans` を空にした `compare.html` でも、エラーなく開くこと。縦に長い案（2400px）を、枠の中でスクロールできること。スクリーンショットを撮って、目で見て確かめる。
- [ ] **Step 7: コミット**
  ```bash
  git add plugins/html-report/skills/create/compare-template.html tests/test_compare_template.py
  git commit -m "feat: 比較ページのプレビューを、ウィンドウの大きさに合わせて縮小して表示する"
  ```

### Task 2: 完了条件（SPEC・ADR・台帳・計画の移動）

**Files:**
- Modify: `docs/spec/compare-page.md`（62・66・197 行付近の記述、「進み具合」）
- Modify: `docs/README.md`（台帳）
- Delete: 退避した SPEC 下書き（`Spec:` のフォルダの `...-design.md` と `...-design-tree.svg`）
- Move: `docs/plans/compare-preview-fit.md` → `docs/plans/archive/compare-preview-fit.md`

**Interfaces:**
- Consumes: タスク 1 の実機確認の結果（確認した日付と、確認したウィンドウの大きさ）。

- [ ] **Step 1: SPEC を実装に合わせる** — `docs/spec/compare-page.md`。
  - 画面のスケッチの「案の表示（iframe。幅 1280px 固定。横にスクロールできる）」を「案の表示（iframe。幅 1280px を、枠の幅に合わせて縮小。上限 100%）」に直す。
  - 「プレビューは、残りの高さを使う。」を「プレビュー枠の高さは、ウィンドウの高さ（`100dvh`、最小 320px）。ページ全体を縦にスクロールして見る。倍率は、枠の幅 ÷ 1280（上限 1、下限なし）で、ウィンドウの大きさが変わるたびに計算し直す。バッジに倍率を出す。」に直す。
  - 「私の判断」の「幅 1280px 固定」を「幅 1280px のまま、枠の幅に合わせて縮小」に直す。
  - 「進み具合」に、タスク 1 の実機確認（日付、Playwright MCP、確認した大きさ 1280×720・1600×1000・900×700・400×600、結果）を、確認済みの項目として足す。
  - 非目標とリスク（`docs/grill-spec` の SPEC の「非目標」「リスク」）を、同じ文書の該当する節に、簡潔に足す: 縮小と等倍の切替ボタン・`browser_resize` の追加・案の縦全体の収め込み・縮小の下限は作らない／狭いウィンドウでは文字が小さい／案が縦に長いと iframe 内の縦スクロールが残る／開いた直後はプレビュー枠の上部しか見えない。
- [ ] **Step 2: ADR の要否を判断する** — 新しい ADR は書かない（表示の細部の決定で、`adr/0001` の決定を置き換えない）。計画の完了報告にその旨を書く。
- [ ] **Step 3: 退避した SPEC 下書きを削除する** — `Spec:` のフォルダの 2 ファイルを、パスを 1 つずつ指定して削除する。
- [ ] **Step 4: 台帳を更新する** — `docs/README.md`: `spec/compare-page.md` の「内容」の末尾に「、プレビューは枠の幅に合わせて縮小して表示する」を足す。「実装計画」の表の `plans/compare-preview-fit.md` の行を削除する（アーカイブへ移すため。表が空になるなら、見出しごと削除する）。
- [ ] **Step 5: 計画を完了にして移す** — この文書の先頭を `状態: 完了` に直し、`mv docs/plans/compare-preview-fit.md docs/plans/archive/compare-preview-fit.md`（計画はまだ未追跡なので、`git mv` は使わない）。
- [ ] **Step 6: 全検査** — `PYTHONUTF8=1 .venv/Scripts/python -m pytest -ra`、`-m ruff check .`、`-m ruff format --check .`。期待: すべて PASS。
- [ ] **Step 7: コミット**
  ```bash
  git add docs
  git commit -m "docs: 比較ページのプレビューの縮小表示を SPEC に反映する"
  ```

## 実装での変更
- `resize` イベントの代わりに、枠（`previewBox`）を `ResizeObserver` で監視した。Playwright の `browser_resize` の直後、`resize` の時点では枠の寸法が古く、倍率が 1 回遅れたため。枠の大きさが変わる原因（ウィンドウ・スクロールバー・拡大率）に、まとめて追従できる。
- 実機の確認では、`scrollWidth === clientWidth` は成り立たない（枠が `overflow: hidden` で、`scrollWidth` は縮小前の幅を返す）。見た目の幅（`getBoundingClientRect().width`）が枠の幅以下であることで確かめた。
