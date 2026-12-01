---
name: doctor
description: html-report が動く環境かを点検し、足りないものと対処の手順を出す。Playwright MCP・artifact-design・dataviz・artifact-diagramming・openpyxl・python-pptx の有無（と OS）と、GitHub をマーケットプレイスに登録していれば最新版かどうかを、項目ごとに伝える。「環境を点検して」「doctor」「動かない原因を調べて」と頼まれたときに使う。何も変更しない（Playwright がファイルを作ることはある）。レポートの作成には使わない（create）。Windows 専用。
disable-model-invocation: true
---

# doctor: 環境の点検

html-report の動作に必要な環境を点検し、結果を、共通の行形式で報告する。足りないものには、対処を次の行に添える。点検だけを行い、インストールや設定の変更はしない（Playwright MCP の確認で、Playwright が出力先にファイルを作ることはある）。

## 用語
| 用語 | 意味 |
|---|---|
| `[OK]` | 満たしている |
| `[NG]` | 必須のものが足りない |
| `[任意]` | なくても動く（使う機能のときだけ要る）ものが足りない |
| `[情報]` | プラグインのバージョンと、最新版の確認結果 |
| Playwright MCP | ブラウザを操作するツール群。作った HTML を `file://` で開いて確かめるのに使う |
| ToolSearch | 遅延読み込みのツールを探すツール |
| `artifact-design` | デザインの指針を持つスキル |
| `dataviz` | グラフの指針を持つスキル |
| `artifact-diagramming` | 図の指針を持つスキル |

出力は、1 行 1 項目で、`[OK]`・`[NG]`・`[任意]`・`[情報]` のどれかを先頭に付け、対処は次の行に「→」で書く。

## 全体の流れ
| 手順 | やること | 終わりの目印 |
|---|---|---|
| 1 OS の確認 | Windows かを確かめる | OS の行を出した |
| 2 Playwright MCP の確認 | ブラウザツールがあり、`file://` を開く許可つきで登録されているかを確かめる | Playwright MCP の行を出した |
| 3 `artifact-design` の確認 | スキルの一覧を確かめる | `artifact-design` の行を出した |
| 4 `dataviz` の確認 | スキルの一覧を確かめる | `dataviz` の行を出した |
| 5 `artifact-diagramming` の確認 | スキルの一覧を確かめる | `artifact-diagramming` の行を出した |
| 6 Python ライブラリの確認 | `openpyxl` と `python-pptx` が使えるかを確かめる（XLSX・PPTX を読むときだけ要る） | `openpyxl` と `python-pptx` の行を出した |
| 7 プラグインのバージョンの確認 | 現在のバージョンと、GitHub の最新を比べる | バージョンの行を出した |

## 手順

### 手順1: OS の確認
目的: 対応する OS（Windows）で動いているかを確かめる。

Platform が `win32`（Windows）なら `[OK]`、それ以外は `[NG]`。

### 手順2: Playwright MCP の確認
目的: ブラウザツールがあり、作った HTML を `file://` で開く許可つきで登録されているかを確かめる（ブラウザは開かない）。

- `mcp__playwright__browser_navigate` などのブラウザツールが、ツールの一覧か ToolSearch で見つかり、`claude mcp list`（Bash）の `playwright` の行に `--allow-unrestricted-file-access` があれば `[OK]`。ブラウザは開かない。
- ブラウザツールが見つからなければ `[NG]`。
- `playwright` の行があり、`--allow-unrestricted-file-access` がなければ `[NG]` とし、「Playwright MCP が `--allow-unrestricted-file-access` なしで登録されている」と伝える（`[NG] Playwright MCP: --allow-unrestricted-file-access なしで登録されています`）。
- `playwright` の行を読めて、`--isolated` がなければ、`[OK]` の行の次に、`[任意] Playwright MCP の同時利用: --isolated が付いていません（複数のセッションで同時に使うと already in use になることがあります）` と、対処の行 `  → README の導入方法の手順 2 で、削除してから --isolated 付きで登録し直す` を出す（`[NG]` にしない）。同時に使わない人には要らない。
- `claude mcp list` の承認が得られなかったときは、`[NG]` にせず、`[OK] Playwright MCP: ツールはあります（登録のフラグは、承認されなかったため確認していません）` とする。
- `playwright` の行がない、または `claude mcp list` を実行できないときも、`[NG]` にせず、`[OK] Playwright MCP: ツールはあります（登録のフラグは、確認できなかったため確認していません）` とする。
- ツール結果がファイルのパスを報告したとき（Playwright が出力先にスナップショットなどを書いたとき）は、消さずに、次の行に `  → Playwright が <パス> を作った（不要なら削除してよい）` と書く。
- `mcp__claude-in-chrome__*` があっても `[OK]` としない。

### 手順3: `artifact-design` の確認
目的: デザインの指針のスキルが使えるかを確かめる。

スキルの一覧に `artifact-design` があれば `[OK]`、なければ `[NG]`。

### 手順4: `dataviz` の確認
目的: グラフの指針のスキルがあるかを確かめる（なくても動く）。

スキルの一覧にあれば `[OK]`、なければ `[任意]`（未導入でも動く）。

### 手順5: `artifact-diagramming` の確認
目的: 図の指針のスキルがあるかを確かめる（なくても動く）。

スキルの一覧にあれば `[OK]`、なければ `[任意]`（未導入でも動く）。

### 手順6: Python ライブラリの確認
目的: XLSX・PPTX を読むための Python ライブラリがあるかを確かめる（なくても動く）。

先に Python を選ぶ。Bash で `which -a python python3 py` を実行して、PATH にある候補を並べ、パスに `WindowsApps` を含むもの（起動できないスタブ）を除く。残りを先頭から順に試し、最初に起動できたものを使う。選んだ Python で `-I -c "import openpyxl"` と `-I -c "import pptx"` を実行する。使えれば `[OK]`、起動できてライブラリがなければ `[任意]`（XLSX・PPTX を読むときだけ要る）。候補が 1 つも残らない、またはどれも起動できなければ、ライブラリの 2 行の代わりに `[任意] Python: 起動できません（未導入か、WindowsApps のスタブ）` の 1 行を出し、次の行に `  → 設定の「アプリ実行エイリアス」で python.exe を切るか、本物の Python を PATH の先頭に置く` を書く。承認の確認が出る。承認されないときは `[任意]`（確認できなかった）にする。

### 手順7: プラグインのバージョンの確認
目的: html-report 本体の現在のバージョンと、GitHub 上の最新を比べる。

読み取りだけを行う。行の頭は `[情報] プラグインのバージョン: v<現在のバージョン>`。次の順に調べる（番号は、この手順の中の番号）。
1. `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` の `version` を、現在のバージョンとする。読めないとき（承認されなかったときを含む）は、`[情報] プラグインのバージョン: 確認できませんでした（<理由>）` の 1 行だけを出して終わる。
2. `~/.claude/plugins/known_marketplaces.json` を読む。ファイルを読めないときは、下の 3 の「確認できませんでした」の扱いにする。`html-report` の項目がないとき、または `html-report` の `source` が `"source": "github"` でないとき（`--plugin-dir` で使っている場合など）は、「（GitHub のマーケットプレイスに登録していないため、最新かは確認しません）」を続けて終わる。
3. 2 の `source.repo` を使い、Bash で `curl -fsS --max-time 10 https://raw.githubusercontent.com/<repo>/HEAD/plugins/html-report/.claude-plugin/plugin.json` を実行し、`version` を最新のバージョンとする（GitHub から最新の plugin.json を取り寄せる）。取得できないとき（10 秒で応答がないときを含む）、または 2 のファイルを読めないときは、「（最新のバージョンを確認できませんでした: <理由>）」を続け、次の行に「  → ネットワークにつながっているか、github.com への通信を止めていないかを確認する」を書いて終わる。
4. 現在と最新を、`MAJOR.MINOR.PATCH` の数値で比べる。現在が最新以上なら「（最新です）」。最新が大きければ「（GitHub に v<最新> があります）」を続け、次の 3 行を書く。
   - `  → /plugin marketplace update html-report を実行する`
   - `  → /plugin update html-report@html-report を実行する`
   - `  → Claude Code を開き直す`

## 対処の案内と出力の形
`[NG]` の項目には、README の該当する節を添える。
- OS → 「導入方法」の冒頭
- Playwright MCP → 「導入方法」の 2
- `artifact-design` → 「導入方法」の冒頭

出力の例:

```
[OK] OS: Windows
[OK] Playwright MCP: 使えます
[任意] Playwright MCP の同時利用: --isolated が付いていません（複数のセッションで同時に使うと already in use になることがあります）
  → README の導入方法の手順 2 で、削除してから --isolated 付きで登録し直す
[NG] artifact-design: 使えません
  → README の「導入方法」の冒頭を見る
[任意] dataviz: 未導入（なくても動く）
[任意] artifact-diagramming: 未導入（なくても動く）
[任意] openpyxl: 未導入（XLSX を読むときだけ要る）
  → pip install openpyxl を実行する
[任意] python-pptx: 未導入（PPTX を読むときだけ要る）
  → pip install python-pptx を実行する
[情報] プラグインのバージョン: v0.4.0（最新です）
```

出力は、項目の行と対処の行だけにする（前置きや結びの文は付けない）。
