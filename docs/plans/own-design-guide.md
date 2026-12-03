状態: 進行中

# デザイン指針の自前化 実装計画

> **実装者へ:** superpowers:subagent-driven-development か superpowers:executing-plans で、タスクごとに進める。手順はチェックボックスで追う。

**目標:** `artifact-design` への依存をなくし、デザインの指針を `references/design.md` に持つ。

**方針:** 新しい references を 1 つ足し、SKILL.md と generate.md の参照を差し替える。環境の確認は OS と Playwright MCP の 2 つにする。テストは、文面の検査（`tests/test_plugin.py`）を新しい文面に合わせる。

**技術:** Markdown の手順書、pytest、ruff（`.venv/Scripts/python -m pytest`）。

**SPEC:** `docs/spec/own-design-guide.md`

## 全体の制約
- 本文は常体。パスはリポジトリ直下から書く。
- スキルの本文を写さない。公開向けの規定（Google Fonts、CDN、mermaid、公開・プレビュー）を `design.md` に入れない。
- references どうしは、ファイル名で参照しない（`test_createのreferencesから別のファイルを参照しない`）。
- references の先頭 5 行に「読むとき」と「何のための手順書か」を書く。
- create と doctor の「環境の判定方法」は、同じ文面にそろえる。
- 版（`plugin.json` の `version`）は上げない。
- 作業はブランチ `feat/own-design-guide` で行う。main に commit しない。

## レビューの重点
- `grep -r artifact-design plugins README.md tests` が 0 件になる（`SCENARIOS.md` の過去の結果欄は、履歴なので残す）。
- doctor の手順の番号を詰めたあと、`doctor_step(n)` を使うテストと、全体の流れの表が食い違わない。
- `design.md` が、既存の「HTML の仕様」（外部読み込みなし、PC 幅 1280px、ダークモードは依頼があるときだけ）と矛盾しない。

## ファイルの構成
- 新規: `plugins/html-report/skills/create/references/design.md`（デザインの作法。手順4〜6 の前に読む）
- 変更: `references/generate.md`、`skills/create/SKILL.md`、`skills/doctor/SKILL.md`、`README.md`、`plugin.json`、`NOTICE`、`tests/test_plugin.py`、`tests/SCENARIOS.md`
- 見直すだけ: `docs/images/flow.svg`（「環境と素材」の語。数は書かれていないので、変更は要らない見込み）

### Task 1: design.md を足し、create の参照を替える

**ファイル:**
- 新規: `plugins/html-report/skills/create/references/design.md`
- 変更: `references/generate.md`（手順4・5、「`artifact-design` の指針との衝突」の節）、`skills/create/SKILL.md`、`tests/test_plugin.py`

**インターフェース:**
- 作るもの: `design.md`（`## ` 見出しで、方向・配色・書体と文字組み・レイアウト・見せ方・文言・組み立て）。create の「使うファイル」に、`${CLAUDE_PLUGIN_ROOT}/skills/create/references/design.md`（手順4〜6）として載る。

- [ ] **手順1: テストを先に直す（失敗させる）**
  - `test_plugin.py:230` 付近のファイル一覧に `"skills/create/references/design.md"` を足す。
  - `test_createのreferencesが使うファイルに載り_先頭の説明がある`（`:605` 付近）の `[p.name for p in REFS]` を `["design.md", "generate.md", "materials.md", "select.md", "verify.md"]` にする。
  - `test_createがデザイン方向を案ごとに決める`（`:417`）の `assert "artifact-design" in direction` を、`assert "design.md" in direction` に替える。
  - doctor の検査（`:445`）と README の検査（`:263`）は、ここでは触らない（タスク 2・3）。
- [ ] **手順2: 失敗を確かめる**
  - 実行: `.venv/Scripts/python -m pytest tests/test_plugin.py -q`
  - 期待: `design.md` がないことで失敗する。
- [ ] **手順3: `design.md` を書く**
  - 先頭 5 行に「読むとき: create の手順4 に入る直前」と「何のための手順書か: …」を入れる。手順の見出し（`### 手順N:`）は使わない。
  - 項目は仕様の設計 1 のとおり。読み物として仕上げる、配色（`:root` のトークン 4〜6 個、意味の色は強調色と別、ありがちな組み合わせを避ける）、書体（日本語のシステムフォントのスタック、サイズの段階、行の長さ、数字の桁）、レイアウト（`flex`・`grid`・`gap`、余白をそろえる、表の横スクロール、切れた文字は不具合）、見せ方（要約が先、状態は形でも）、文言、組み立て。
  - 「最初の状態で全部見える」「ダークモード」は、`generate.md` の「HTML の仕様」を指すだけにする（ファイル名は書かず、「HTML の仕様」と書く）。
- [ ] **手順4: `generate.md` を直す**
  - 手順4 の冒頭「`artifact-design` スキルを呼び出して…従わない」の 1 行を削除する。手順5 の「手順4 で読んだ `artifact-design` の指針とあわせ」を「手順4 の前に読んだデザインの指針とあわせ」に替える。
  - 「`#### artifact-design の指針との衝突`」の節を削除する。節にだけあった規定は、「HTML の仕様」に既にあるので移さない。「確認と報告は、手順7・9・11 に従う」と「Artifact ツールなどで公開しない」は、SKILL.md の「守ること」にあるので落としてよい。
- [ ] **手順5: `SKILL.md` を直す**
  - 冒頭の段落の「デザインは `artifact-design` の指針に従う（読むだけで、Artifact として公開しない）」を「デザインは `design.md` の指針に従う」にする。用語表の `artifact-design` の行を削除する。
  - 「環境の判定方法」の `artifact-design` の行を削除する。「止まるとき」の手順1 を「OS・Playwright MCP のどちらかが使えない」にする。全体の流れの手順1 を「OS・Playwright MCP が使えるかを確かめる」「2 つとも『使える』」にする。手順1 の本文の「3 つ」を「2 つ」にし、README の節の案内を「Playwright MCP は『導入方法』の 2、OS は『導入方法』の冒頭」にする。
  - 「使うファイル」の手順4〜6 の行を、`generate.md` に加えて `design.md` も載せる（`design.md` の行を足す）。手順4 の本文に「`design.md` を読み、デザインの指針に従う」を足す。
- [ ] **手順6: 通ることを確かめる**
  - 実行: `.venv/Scripts/python -m pytest tests/test_plugin.py -q` と `.venv/Scripts/python -m ruff check .` と `.venv/Scripts/python -m ruff format --check .`
  - 期待: create 側のテストが通る。doctor と README の検査は、タスク 2・3 で直すので、失敗が残ってよい（失敗が `artifact-design` を含む doctor・README の検査だけであること）。
- [ ] **手順7: commit**
  - `git add plugins tests docs && git commit -m "feat: デザインの指針を design.md に持ち、create が artifact-design に頼らない"`

### Task 2: doctor から artifact-design を外す

**ファイル:** 変更: `skills/doctor/SKILL.md`、`tests/test_plugin.py`

- [ ] **手順1: テストを直す（失敗させる）**
  - `:445` 付近の phrase の一覧から ``"`artifact-design`"`` を外す。その手前にあるテスト（`:440` 周辺）が doctor と create の「環境の判定方法」を比べているなら、create 側の文面と一致することを、そのまま使う。
  - doctor の手順の番号を使うテスト（`doctor_step(1)` のみ。ほかに `doctor_step(n)` を使う箇所はない）は変えない。
- [ ] **手順2: `doctor/SKILL.md` を直す**
  - description から `artifact-design・` を削除する。用語表の行を削除する。全体の流れの手順3 の行を削除し、手順4〜7 を 3〜6 にする。本文の「### 手順3: `artifact-design` の確認」の節を削除し、手順4〜7 の見出しの番号を 3〜6 にする。
  - 「対処の案内と出力の形」の `artifact-design` の行と、出力の例の `[NG] artifact-design` の 2 行を削除する。
  - 手順の文中の「手順N」の参照があれば、番号の変更に合わせる（`手順6` の Python 選び、など）。
- [ ] **手順3: 通ることを確かめる**
  - 実行: `.venv/Scripts/python -m pytest tests -q`（README の検査だけが、`:263` で失敗する見込み）。
- [ ] **手順4: commit** — `git commit -m "feat: doctor が artifact-design を点検しない"`

### Task 3: README・メタ情報・シナリオを直し、完了条件を満たす

**ファイル:** 変更: `README.md`、`plugins/html-report/.claude-plugin/plugin.json`、`plugins/html-report/NOTICE`、`tests/test_plugin.py`、`tests/SCENARIOS.md`、`docs/spec/own-design-guide.md`、`docs/adr/0002-…md`（新規）、`docs/README.md`

- [ ] **手順1: テストを直す（失敗させる）** — `:263` の `assert "artifact-design" in prerequisites` を `assert "artifact-design" not in prerequisites` にする。
- [ ] **手順2: README を直す**
  - 35 行目の `artifact-design` の行を削除する。128 行目「OS・Playwright MCP・`artifact-design` のどれかが使えない」を「OS・Playwright MCP のどちらかが使えない」にする。
  - 「導入方法」の冒頭の説明で、doctor の項目数や `artifact-design` を数えている箇所があれば直す。
- [ ] **手順3: メタ情報** — `plugin.json` の keywords から `"artifact-design"` を外す。`NOTICE` の「実行時に使うスキル・MCP」の行から「artifact-design スキル（必須）、」を外す。
- [ ] **手順4: `SCENARIOS.md` の 26 行目** — 「6 項目」を「5 項目」にし、`artifact-design` を外す。過去の実施結果の欄の文は、履歴なので変えない。直す箇所の末尾に「※ 2026-12-04 に、`artifact-design` の点検をやめた」と添える。
- [ ] **手順5: 図の見直し** — `docs/images/flow.svg` の「環境と素材」に、環境の項目の数や `artifact-design` がないことを確かめる（変更は要らない見込み）。
- [ ] **手順6: 全部を確かめる**
  - 実行: `.venv/Scripts/python -m pytest`、`.venv/Scripts/python -m ruff check .`、`.venv/Scripts/python -m ruff format --check .`
  - 実行: `grep -rn artifact-design plugins README.md tests docs/usage.md docs/development.md docs/troubleshooting.md`
  - 期待: テストと ruff が通る。grep は、`tests/SCENARIOS.md` の過去の結果欄だけが残る。
  - create と doctor の「環境の判定方法」が同じ文面であることを、目で比べる。
- [ ] **手順7: 完了条件（規則）**
  - SPEC `docs/spec/own-design-guide.md` を、実装した動作に合わせる。
  - ADR `docs/adr/0002-own-design-guide.md`（状態: 採用）を書く。決定は「デザインの指針を自前で持つ」。採らなかった案は B・C。台帳 `docs/README.md` に載せる。
  - この計画の先頭を `状態: 完了` にして、`docs/plans/archive/` へ移す。
  - commit: `git commit -m "docs: artifact-design への依存をやめた記録と、README の更新"`
