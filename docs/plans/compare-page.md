状態: 進行中

# 比較ページ Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `create` の案の選択を、1 枚の比較ページ（`compare.html`）で見比べ、案・署名・ロゴ・保存先をページで決める形に変える。

**Architecture:** 手順書（SKILL.md・references）とテンプレート HTML だけのプラグインなので、変更は文章と `compare-template.html` と、それを検査する `tests/`。案は作業フォルダに書き、比較ページが iframe で表示し、決定は `window.__handoff` に置かれて Claude が `browser_evaluate` で読む。

**Tech Stack:** Markdown の手順書、静的 HTML・JS、pytest（`.venv/Scripts/python -m pytest`）、ruff。実機確認は Playwright MCP。

**Spec:** `docs/spec/compare-page.md`（2026-11-29 に、`file://` の iframe 表示・sandbox・待ち・`__reject` を最小のひな形で確認済み）

## Global Constraints
- ブランチ: `feat/compare-page` を `docs/compare-page-spec` から切る。main へ直接 commit しない。
- `create/SKILL.md` の先頭（`## 手順` より前。`${CLAUDE_PLUGIN_ROOT}` を 70 文字の例に置き換えて数える）は **5000 文字以内**。今は 4714 文字。増やした分は、同じ作業で別の記述を短くして収める（`test_createの先頭が5000文字以内`）。
- `SKILL.md` の手順以降と `references/*.md` に `${` を書かない（作業フォルダは、先頭の「使うファイル」で定義し、手順側は「作業フォルダ」と呼ぶ）。`references/` から別のファイルを参照しない。
- 手順の名前は変えない（11 個。`test_createが完成版を案ごとに作って選ばせる` が一覧を固定）。各手順は `目的: ` で始まる。
- 「環境の判定方法」は変えない（doctor と同じ文面を保つ）。
- 比較ページの CSP は、次の文字列と完全に一致させる: `default-src 'none'; frame-src file:; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'`。案の CSP（`SKILL.md` の「守ること」）は変えない。
- iframe は `sandbox="allow-scripts"` だけ。`allow-same-origin`・`allow-top-navigation`・`allow-forms`・`allow-popups` を付けない。`sandbox` を `src` より先に設定する。
- 待ちの関数は SPEC の文字列のとおり（約 100 秒、18 回）。
- 各 Task のあとに `.venv/Scripts/python -m pytest -q` と `.venv/Scripts/python -m ruff check .`・`.venv/Scripts/python -m ruff format --check .` が通る。

## Review Focus
仕様が暗に求めるが、どの Task の本文も直接は書いていない入力。各行のテストを、持ち主の Task に足した。

1. 題名・案名に空白や日本語が入る → iframe の `src` が壊れない（Task 1: `encodeURIComponent`）。
2. 案が 1 つだけ（不正を除いた結果、記録から作った場合） → タブ 1 つで保存と作り直しが動く（Task 1・3）。
3. 保存先に `C:\Windows`・`..`・予約名・`/` 区切りの `D:/out` を入れる → 拒否されるか正規化され、案・署名・ロゴの選択は残る（Task 3 の記述、Task 6 の実機）。
4. 同名ファイルがすでにある、または移動の途中で作られる → 上書きされず連番になる（Task 3: `mv -n` と移動元の確認）。
5. 利用者が約 30 分、押さない・ウィンドウを閉じる → 続行の質問、または `browser_evaluate` のエラー経路になる（Task 3）。

---

### Task 0: ブランチを切る

- [ ] **Step 1:** `git switch -c feat/compare-page`（今のブランチは `docs/compare-page-spec`。SPEC の 3 つのコミットを引き継ぐ）。Expected: `git branch --show-current` が `feat/compare-page`。

### Task 1: 比較ページのテンプレート

**Files:**
- Create: `plugins/html-report/skills/create/compare-template.html`
- Create: `tests/test_compare_template.py`

**Interfaces:**
- Produces: テンプレートの差し込み口は `<script type="application/json" id="data">` の中身 1 か所だけ。JSON の形:
  `{"plans": [{"name": str, "desc": str, "broken": bool, "file": str}], "signature": null | {"default": bool}, "logo": null | {"default": bool}, "saveDir": str}`
  （`null` ならチェックを出さない。`saveDir` が空なら空欄。`<` は `\u003c`）。
- Produces: `window.__handoff`（SPEC の形: `pick`・`signature`・`logo`・`saveDir`・`crossDrive`・`redo`）と、`window.__reject(message: string, opts?: {crossDrive?: boolean}): void`（`__handoff` を消し、欄を有効に戻し、理由を出す。`opts.crossDrive` が真なら「別のドライブに保存する」のチェックを出す。入力済みの値は残す）。
- Produces: 「参照…」ボタンが `window.__request = {type: "browse"}` を置き（参照と保存のボタンを無効にし、案内を出す）、`window.__setDir(path: string | null): void` が `__request` を消してボタンを戻し、`path` があれば保存先の入力欄に入れる。

- [ ] **Step 1: 失敗するテストを書く** `tests/test_compare_template.py`。`TEMPLATE = PLUGIN/"skills/create/compare-template.html"` を読み、次をテスト名つきで確かめる。
  - `test_CSPが決めた文字列と一致する`: meta の `content` が Global Constraints の文字列と等しい。
  - `test_外部URLとformと危険な書き方がない`: `http://`・`https://`・`<form`・`eval(`・`new Function`・`innerHTML`・`outerHTML`・`document.write`・`addEventListener("message"`・`onmessage` のどれも含まない。
  - `test_iframeのsandboxはallow_scriptsだけでsrcより先に設定する`: `setAttribute('sandbox', 'allow-scripts')`（引用符は `'`・`"` どちらでも）が `setAttribute('src'` より前にある。`allow-same-origin`・`allow-top-navigation`・`allow-forms`・`allow-popups` を含まない。
  - `test_srcはencodeURIComponentで設定する`（Review Focus 1）。
  - `test_差し込み口はapplication_jsonの1か所`: `type="application/json"` の `<script>` がちょうど 1 つ。`id="data"`。
  - `test___handoffと__rejectを定義する`: `window.__handoff` と `window.__reject` が文字列にある。`textContent` を使い、`innerText` は使わない。
  - `test_保存先の欄と表示中の案で保存と作り直すがある`: ボタンの文言「表示中の案で保存」「作り直す」と、`crossDrive`・`redo`・`saveDir`・`pick`・`signature`・`logo` の語がある。
  - `test_案が1つだけでも保存と作り直しのボタンがある`（Review Focus 2）: 上のボタンは、案の数に依らず固定の要素として書かれている（データから作らない）。
  - `test_iframeの幅は1280px`: `1280` が iframe のスタイルにある。
  - `test_操作がタブより前にある`: 署名・ロゴ・保存先・「表示中の案で保存」のボタンの要素が、タブの要素より、ソース上で前にある。
  - `test_参照ボタンが依頼を置き_setDirが戻す`: `参照` の文言、`window.__request`、`window.__setDir`、`type: "browse"`（引用符は問わない）が文字列にある。`__setDir` は、入力欄へ代入するとき `.value` を使い、`innerHTML` を使わない。
- [ ] **Step 2:** `.venv/Scripts/python -m pytest tests/test_compare_template.py -q`。Expected: ファイルがなく FAIL。
- [ ] **Step 3: テンプレートを書く。** 画面は SPEC の「画面」の図のとおり。次の動作を固定の JS で書く: タブで `iframe` の `src` を替える（説明と崩れの注記も替える）。「表示中の案で保存」で `__handoff` を置き、操作欄を無効にして、ボタンの横に「確認しています…」とだけ出す（受け取りの画面やポップアップは出さない）。`saveDir` が空なら押せない。「作り直す」は `redo` に 2000 文字までの空でない文字列があるときだけ押せて、`pick` は `null`。署名・ロゴのチェックは、データが `null` でないものだけ出し、近くに「表示の切り替えは、保存した HTML に反映されます」と書く。ドライブの確認は `__reject` の `opts.crossDrive` で出す。データの文字列は `textContent` だけで出す。
- [ ] **Step 4:** Step 2 のコマンドで PASS。
- [ ] **Step 5:** `git add plugins/html-report/skills/create/compare-template.html tests/test_compare_template.py` → `git commit -m "feat: 比較ページのテンプレートを追加"`。

### Task 2: 保存（手順6）と検証（手順7・9）を作業フォルダに合わせる

**Files:**
- Modify: `plugins/html-report/skills/create/references/generate.md`（手順6）
- Modify: `plugins/html-report/skills/create/references/verify.md`（手順7・9）
- Modify: `tests/test_plugin.py`

**Interfaces:**
- Consumes: SKILL.md の「使うファイル」が、作業フォルダ（`${CLAUDE_PLUGIN_DATA}/work/YYYYMMDD-HHMMSS/`）を定義する（Task 4 が書く）。この Task の文では、「作業フォルダ」とだけ書く。
- Produces: 手順6 は、案を作業フォルダへ `<案名>.html` で書く。保存先の検査の項目（予約名・システムフォルダ・8.3・UNC・`:`・`..`・別のドライブ・正規化）は、手順6 の節に**残す**（`create_steps()["保存"]` を見る既存テストを保つため）。その前に「この検査は、手順8 で受け取った保存先に行う」と 1 行足す。

- [ ] **Step 1: 失敗するテストを書く。** `test_plugin.py` に追加・直す。
  - `test_create保存の規則`: `"YYYY-MM-DD-題名-案名.html"` の確認を、`"<案名>.html"` と `"YYYY-MM-DD-題名.html"` に替える。`"作業フォルダ"` が `steps["保存"]` にある。
  - 新規 `test_create保存で作業フォルダを新規に作る`: `steps["保存"]` に `mkdir`、`-p` なし、`YYYYMMDD-HHMMSS`、「保存先と同じ文字の検査」がある。
  - 新規 `test_create検証と照合が作業フォルダと移動後のファイル名を指す`: `steps["検証"]` に「作業フォルダ」があり、「案ごとの保存先の絶対パス」がない。`steps["要件との照合"]` に「移動後のファイル名」がある。
  - `test_createの細部の規則`: `"案ごとの保存先の絶対パス"` の確認を `"案ごとの作業フォルダのパス"` に替える。
- [ ] **Step 2:** `.venv/Scripts/python -m pytest tests/test_plugin.py -q -k "create保存 or create検証 or createの細部"`。Expected: FAIL。
- [ ] **Step 3: `generate.md` 手順6 を直す。** 書き先を作業フォルダにする（`mkdir` は `-p` なし・既存なら別名・保存先と同じ文字検査・通らなければ止まる）。ファイル名は `<案名>.html`（案名の文字の規則は今のまま）。保存先に関する記述（依頼文から取る・既定は起動したフォルダ・「同名ファイルは聞く」・「別のドライブは保存前に確認する」・「保存先を聞く」）は、手順8 の方式（ページの入力欄・拒否は `__reject`・同名は連番）に合わせて書き直す。検査の項目は残す。
- [ ] **Step 4: `verify.md` を直す。** 手順7: 保存先の記述を作業フォルダに、`start` で開く記述を除く。案は直接 `file://` で開いて検査する（比較ページ内では検査しない）。後始末の「残すのは手順6 で保存した案だけ」を作業フォルダ基準に。手順9: 移したあとのファイルを直す。DOM 検査の `file` の照合は、移動後のファイル名で行う。
- [ ] **Step 5:** Step 2 のコマンドで PASS。続けて `.venv/Scripts/python -m pytest -q`（ここで落ちる他のテストは Task 3・4 の対象。落ちた名前を控え、Task 3・4 で直る見込みのものだけ残っていること）。
- [ ] **Step 6:** commit: `feat: 案を作業フォルダに書き、検証と照合を合わせる`。

### Task 3: 選択（手順8）と後始末（手順10）の手順書

**Files:**
- Modify: `plugins/html-report/skills/create/references/select.md`
- Modify: `tests/test_plugin.py`

**Interfaces:**
- Consumes: Task 1 のテンプレートの JSON の形・`__handoff`・`__reject`。
- Produces: `select.md` が、手順8（比較ページを書く → 開く → 待つ → 値を検証 → 保存先を検査 → 署名・ロゴを直して再検証 → `mv -n` で移す）と手順10（作業フォルダのファイルを 1 つずつ削除、`rmdir`）を定める。

- [ ] **Step 1: 失敗するテストを書く。** `test_plugin.py`:
  - `test_createが案を開くコマンドを誤らない` を、`test_createが比較ページを開いて待つ` に替える。`select` に `compare-template.html`・`browser_navigate`・`sandbox`・`window.__handoff`・待ちの関数の文字列（SPEC のとおり）・`100 秒`・`18 回`・`30 分`・`__reject` がある。`start ""` と `cmd /c` の注意は消える（`"start " not in select`）。
  - `test_createの選択の規則` を直す: 「選ばなかった案のファイルは、このあと削除する（元に戻せない）」と「案のファイルをすべて残し」の確認を外し、`"作り直す"`・`"redo"`・`"毎回行う"`・`"依頼文にデザインの指定があるときも省かない"` を確かめる。作業フォルダを残す場合の「素材の内容が入っている」がある。
  - 新規 `test_create選択が値を検証し保存先を検査する`（Review Focus 3・4）: `select` に `pick`・`signature`・`logo`・`crossDrive`・`2000 文字`・`mv -n`・「移動元が消えた」・`-2`・`__reject`・「別のドライブです。保存してよければチェックしてください」がある。
  - 新規 `test_create選択画面を受け入れたあとに閉じる`: `select` に `browser_close` があり、「受け取りました」がない。保存先を拒否するときは閉じず `__reject` で戻す、という記述がある。
  - 新規 `test_create参照ボタンがフォルダ選択を開く`: `select` に `window.__request`・`__setDir`・`FolderBrowserDialog`・`-STA`・`TopMost`・`timeout`・`600000`・`起動したフォルダ`・「ページの値は、コマンドに渡さない」がある。待ちの関数が `request` を返す形（`{request: window.__request}`）で書かれている。コマンドの文字列に、`<保存先>` や `saveDir` が入っていない。
  - 新規 `test_create選択の例外がある`（Review Focus 2・5）: `select` に「案が 1 つだけ」「`browser_evaluate` がエラー」「AskUserQuestion」「起動したフォルダ」「続行」がある。
  - 新規 `test_create後始末が空の作業フォルダだけrmdirする`: `steps["後始末"]` に `rmdir`、「再帰なし」、「案名のない」、「1 つずつ」がある。
  - `test_createがテンプレートを選ばせて署名とロゴを別々に聞く`: 「別々」の確認を、`select` の「署名」「ロゴ」「チェック」「依頼文に署名が書かれているときは」「記録の `logo` が `false`」に替える。
- [ ] **Step 2:** `.venv/Scripts/python -m pytest tests/test_plugin.py -q -k "比較ページ or 選択 or 後始末 or テンプレートを選ばせて"`。Expected: FAIL。
- [ ] **Step 3: `select.md` の手順8・10 を、SPEC の「流れ」「比較ページ」「決めた内容の渡し方」「保存先を GUI で選ぶ」「保存先の検査とやり直し」「例外の扱い」で書き直す。** `start` の注意（「`cmd /c` と PowerShell は使わない」）は消し、PowerShell はフォルダ選択のときだけ使うと書く。 手順の順: (1) `compare-template.html` を Read し、データを差し込んで作業フォルダへ Write。(2) `browser_navigate` で開き、「Playwright のブラウザのウィンドウで選んでください」と伝える。(3) 待ちの関数を繰り返す。(4) 読んだ値を検証する。(5) 保存先を検査する（手順6 の検査）。(6) 「しない」の署名・ロゴを直し、手順9 と同じ再検証をする。(7) `mv -n` で `YYYY-MM-DD-題名.html` へ移し、移動元が消えたかを確かめる。(8) `browser_close` で選択画面を閉じる（受け取りの画面は出さない。保存先を拒否するときは閉じず、`__reject` で戻す。「作り直す」のときは、依頼を受けた時点で閉じる）。冒頭に、読むのは手順8 に入る直前であることを残す。`${` は書かない。
- [ ] **Step 4:** Step 2 のコマンドで PASS。
- [ ] **Step 5:** commit: `feat: 案の選択を比較ページに替える（手順8・10）`。

### Task 4: SKILL.md を合わせる

**Files:**
- Modify: `plugins/html-report/skills/create/SKILL.md`
- Modify: `tests/test_plugin.py`

**Interfaces:**
- Produces: 先頭に作業フォルダ（`${CLAUDE_PLUGIN_DATA}/work/YYYYMMDD-HHMMSS/`）と `compare-template.html` の定義。「守ること」の質問の列挙は SPEC の「残る質問」（手順3、約 30 分超えの続行、`browser_evaluate` エラー時の案の選択）だけ。

- [ ] **Step 1: 失敗するテストを書く。**
  - `test_createの質問の場所が保存先の確認を含む` を `test_createの質問の列挙が残る質問だけ` に替える。`- AskUserQuestion で聞くのは` の行に、`手順3`・`テンプレート`・`記録`・`30 分`・`browser_evaluate` がある。`保存先`・`上書き`・`ドライブ` がない。
  - `test_createの使うファイルが圧縮のあとの読み直しを案内する`: `start "" "<ファイル名>"` の確認を、`compare-template.html` と `${CLAUDE_PLUGIN_DATA}/work/` と `作業フォルダ` が「使うファイル」にある確認に替える。
  - 新規 `test_createの用語表に比較ページと作業フォルダがある`。
  - 新規 `test_createの止まるときが作業フォルダを指す`: 「止まるときの後始末」に「作業フォルダのパス」があり、「案ごとの保存先の絶対パス」がない。
  - `test_create保存先を依頼文で指定できる`（既存）と `test_READMEが保存先の既定を書く`: 落ちる場合は、新しい挙動（初期値・ページの入力欄）に合わせる。
  - 新規 `test_createはbrowser_closeを事前承認する`: `allowed-tools` に `mcp__playwright__browser_close` がある（`browser_navigate` は、今までどおりない）。`SKILL.md` の `allowed-tools` に足す。
  - `test_createの先頭が5000文字以内` は変えない（これが上限の番人）。
- [ ] **Step 2:** `.venv/Scripts/python -m pytest tests/test_plugin.py -q`。Expected: 上の新規・変更テストが FAIL。
- [ ] **Step 3: `SKILL.md` を直す。** SPEC の「変更するファイル」の列挙どおり: 用語表（比較ページ・作業フォルダ）、「守ること」の質問の列挙と「保存はローカルのファイルだけ」の説明、「止まるとき」（手順3 の AskUserQuestion。手順8 は、`browser_evaluate` のエラーで AskUserQuestion に替わる）、「止まるときの後始末」、流れの表（手順6・8・10 の「やること」と「終わりの目印」）、「使うファイル」（`start` の段落を、作業フォルダ・`compare-template.html`・比較ページを開く説明に替える）、手順6〜11 の節の説明、手順11 の「保存先は『なし』」。5000 文字を超えるときは、手順の表の文を短くする・「止まるときの後始末」の文を `select.md` へ移す、で収める。
- [ ] **Step 4:** `.venv/Scripts/python -m pytest -q` と ruff が全部通る。
- [ ] **Step 5:** commit: `feat: create の手順書を比較ページに合わせる`。

### Task 5: README・図・手動シナリオ

**Files:**
- Modify: `README.md`（使い方の選択の説明。導入方法の Playwright の節に、案を開くウィンドウの注記）
- Modify: `docs/images/flow.svg`、`docs/images/overview.svg`（案を開く・選ぶの部分）
- Modify: `tests/SCENARIOS.md`（SPEC の手動確認 5〜8 のシナリオを追加）
- Modify: `tests/test_plugin.py`

- [ ] **Step 1: 失敗するテストを書く。**
  - 新規 `test_READMEが比較ページと保存先の入力欄を書く`: README に「比較ページ」「保存先の入力欄」「Playwright のブラウザ」がある。
  - 新規 `test_READMEが選ばれなかった案を残さないと書く`: README に「選ばれなかった案」と「残らない」がある。
  - `test_READMEの削除の前に警告があり_流れの図が戻りを示す`・`test_READMEの使い方で選択のあとに後始末と報告が出る` は、alt と SVG の文言（「選択と照合」→「後始末と報告」、「案の生成に戻る」）を保ったまま通ること。
  - 新規 `test_手動シナリオに比較ページがある`: `tests/SCENARIOS.md` に「比較ページ」「`C:\Windows`」「別のドライブ」「`-2`」「作り直す」がある。
- [ ] **Step 2:** Expected: 新規が FAIL。
- [ ] **Step 3:** README の該当節と図を直す。README の規則（`~/.claude/reference/readme-rules.md`）に従い、140 行以内（今 139 行。増やす分は、置き換えで相殺する）。`rsvg-convert` などで SVG を PNG にして目で確かめる（図の文字が枠に収まること）。SCENARIOS.md に、SPEC の手動確認の 5〜8 を、手順と期待結果の形で足す。
- [ ] **Step 4:** `.venv/Scripts/python -m pytest -q`、ruff、`wc -l README.md`（140 以下）。
- [ ] **Step 5:** commit: `docs: README・図・手動シナリオを比較ページに合わせる`。

### Task 6: 実機の通し確認

**Files:**
- Modify: `docs/spec/compare-page.md`（「確かめること」の未確認の項目の結果）

- [ ] **Step 1:** `tests/work` ではなく、git 管理外の作業フォルダ（例: `D:\work\compare-check`）で、`claude --plugin-dir <リポジトリ直下>\plugins\html-report` を起動し、`tests/fixtures/sales.csv` から `create` を実行する。
- [ ] **Step 2: 確かめる**（SPEC の手動確認と、未確認の 2 点）:
  - 比較ページが Playwright のウィンドウで見え、利用者が操作できる（ヘッドレスでない）。
  - 案が 1280px 幅で、直接開いたときと同じ見た目。
  - 保存先に `C:\Windows`・`..\x`・`NUL`・`D:/out`（`/` 区切り）を入れたときの拒否と正規化。拒否のあとも、案・署名・ロゴの選択が残る。
  - 別のドライブでチェックが出て、チェックなしでは拒否される。
  - 「参照」で、フォルダ選択がほかのウィンドウの前に出る。日本語のフォルダ名が文字化けしない。取り消しで入力欄が変わらない。PowerShell の確認が、どう出るか（SPEC の手動確認 9）。
  - 同名ファイルがあるとき `-2` で保存され、報告に出る。
  - 「作り直す」で案が作り直され、比較ページが開き直る。
  - 保存先が受け入れられたあと、選択画面が自動で閉じ、確認のポップアップが出ない。
  - 終了後、作業フォルダが消え、保存先に選ばれなかった案がない。
  - 結果を、手順ごとに記録する。
- [ ] **Step 3:** 結果を SPEC の「確かめること」に書き（確認済み・未確認を区別する）、commit: `docs: 比較ページの実機確認の結果を SPEC に追記`。直す点が出たら、該当の Task に戻って直す。

### Task 7: 完了条件（docs-rules.md）

**Files:**
- Modify: `docs/spec/compare-page.md`
- Create: `docs/adr/0001-compare-page-in-playwright-browser.md`
- Modify: `docs/README.md`
- Move: `docs/plans/compare-page.md` → `docs/plans/archive/compare-page.md`

- [ ] **Step 1:** SPEC を、実装した動作に合わせる（現状と食い違う記述を直し、「進み具合」を足す）。
- [ ] **Step 2:** ADR を 1 件書く（状態: 採用）。決定: 案を既定ブラウザではなく Playwright のブラウザの比較ページで開く。理由: 貼り付けなしで結果を読むため。採らなかった案: 既定ブラウザ + 貼り付け、`srcdoc` 埋め込み。結果: 利用者は Playwright のウィンドウを見て選ぶ。
- [ ] **Step 3:** `docs/README.md` の台帳に、ADR を載せる（`plans/compare-page.md` は、移動後は載せない）。
- [ ] **Step 4:** この計画の先頭を `状態: 完了` にして、`git mv docs/plans/compare-page.md docs/plans/archive/`。
- [ ] **Step 5:** `.venv/Scripts/python -m pytest -q` と ruff が通る。commit: `docs: 比較ページの SPEC・ADR・台帳を更新し、計画を完了にする`。版は上げない（上げるかは、リリースのときに `docs/development.md` に従って決める）。PR は、利用者に確認してから作る。
