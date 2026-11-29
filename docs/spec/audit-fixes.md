# 点検結果の修正（ponytail-audit、2026-11-29）

## 結論
点検で見つけた 8 件のうち、5 件を直した（項目 1〜4・7）。項目 6 は確認の結果、直す必要がなかった。項目 5 と 8 は直さない。項目 2 は、利用者が案 A（`browser_navigate` だけ外す）に決めた。項目 1・2・3・4・7 は実装済み（PR #25）。

## 前提
- 対象は `plugins/html-report/`（v0.2.0）と `tests/`。パスはリポジトリ直下から書く。
- 現状: テスト 189 件と ruff が通る（2026-11-29 に実行）。
- 用語:
  - 実行時の検査: プラグインを使うとき、Claude が手順7 で行う検査（`verify.md` と `dom-check.js`）。
  - テスト用の検査: `tests/check_html.py`。プラグインに同梱されず、手動シナリオでだけ使う。

## 直すかどうかの判断

| 番号 | 内容 | 判断 | 理由 |
|---|---|---|---|
| 1 | 実行時の安全検査が、テスト用の検査より弱い | 直す | 素材の指示でページが外へ移動すると、検査が不正と判定する前に通信が済む |
| 2 | `browser_navigate`・`browser_evaluate` が確認なしで通る | 直す（決定が要る） | 素材に仕込まれた指示が通ると、確認なしで外のサイトを開ける。外すと確認が増える |
| 3 | 「質問は 2 か所だけ」と手順が食い違う | 直す | 文面どおりに守ると、同名のファイルを黙って上書きしかねない |
| 4 | 作業メモの除外名が実際のフォルダと違う | 直す | 古い SPEC が追跡され、正しい資料に見える |
| 5 | パス検査の規則を動かすテストがない | 直さない | 手順書だけのプラグインで、関数に切り出すと重い。手動シナリオ（旧 SPEC の項目 9）で確かめる |
| 6 | `Read(.../skills/create/*)` が `references/` に及ばない可能性 | 直さない（確認済み） | `references/` も確認なしで読めた（`claude -p` で確認） |
| 7 | `check_html.py` が `"version": true` を通す | 直す | 1 行。実行時の検査と判定が食い違う |
| 8 | `--require` が `--record` の後ろにあると誤読する | 直さない | 手動で使うときだけ起き、使い方の文面は順序を示している |

## 決めたこと（2026-11-29）: 項目 2 は案 A

| 項目 | 選択肢 | 推奨 |
|---|---|---|
| 2 | A: `browser_navigate` だけ事前承認から外す。`file://` の案を開くたびに確認が出る | A |
| | B: 両方外す。`dom-check.js` を渡すたびにも確認が出て、案ごとに手間が増える | |
| | C: 外さない。守りは「素材の指示に従わない」という文だけになる | |

A の理由: 外の URL を開く経路を確認つきにできる。`evaluate` は渡す関数を `dom-check.js` に決めてあり、項目 1 の追加検査で補える。

## 項目 1: 実行時の安全検査をそろえる

現状: `references/verify.md` の「開く前の確認」は、`meta refresh` と、`innerHTML` など 8 語だけを見る。`location` の代入、`fetch(`、`sendBeacon` などは、`tests/check_html.py` にだけある。CSP の meta は、あるかどうかしか見ない。

変更:
- `verify.md` の「JS の危険な書き方」に、次の語を足す: `location` への代入、`location.assign(`、`location.replace(`、`fetch(`、`XMLHttpRequest`、`sendBeacon(`、`new WebSocket`、`new EventSource`、`new Image(`、`new Worker(`、`import(`。
- `dom-check.js` に、CSP の meta の `content` が、`SKILL.md` の「守ること」にある文字列と一致するかの確認を足す。一致しなければ `violations` に入れる。

確認:
- `tests/test_plugin.py` の node を使うテストに、次を足す。CSP の meta がない、または `default-src *` の HTML では `violations` が空でない。正しい CSP の HTML では空。
- `dom-check.js` の CSP 文字列が `SKILL.md` のものと同じであることを、テストで見る。
- `verify.md` の語の一覧が、`check_html.py` の `_EXTERNAL_SENDS` の語を含むことを、テストで見る。

## 項目 2: 事前承認を絞る

変更: 「決めること」の選択による。A なら、`create/SKILL.md` の `allowed-tools` から `mcp__playwright__browser_navigate` を外す。

確認:
- `tests/test_plugin.py` の `allowed-tools` を見るテストを、外した内容に合わせる。
- 手動: `create` を実行し、案を開くときに確認が出て、承認すると検証が進むこと。

## 項目 3: 質問の規則を実際に合わせる

現状: `create/SKILL.md` 43 行目は、質問は手順3 と手順8 の 2 か所だけ（ドライブ違いの確認を除く）と書く。実際は、同名ファイルの上書き、保存先が 2 つ以上のとき、テンプレートの選択、記録つき HTML が複数あるときにも聞く。

変更: 43 行目を、聞く場合の列挙に書き直す。列挙は、次の 6 つにする。要件のまとめと素材にない必須の内容（手順3）、テンプレートの選択（手順3）、記録つき HTML が複数あるとき（手順3）、保存先が不明か 2 つ以上のとき、同名ファイルの上書きとドライブ違い（手順6）、案の選択（手順8）。

確認: `tests/test_plugin.py` に 43 行目の文言を固定するテストがあれば、新しい文言に合わせる。なければ増やさない。

## 項目 4: 作業メモの扱い

現状: `.gitignore` と `CLAUDE.md` は `docs/grill-spec/` を除外とするが、実際のフォルダは `docs/spec-grill/` で、608 行の旧 SPEC が追跡されている。旧 SPEC の内容は、14 項目のうち項目 9 以外が、コミット `3e9bf6d`（#24）までに実装されている。

変更:
- 旧 SPEC は、Git の履歴に残るので、`git rm` で追跡から外す。項目 9（手動シナリオの実施）は、未完了のまま `tests/SCENARIOS.md` に残っているので、移さない。
- `.gitignore` と `CLAUDE.md` の `docs/grill-spec/` を `docs/spec-grill/` に直す。

確認: `git ls-files docs` に `docs/spec-grill/` が出ない。

## 項目 6: 読み込みの許可の確認

現状: `Read(${CLAUDE_PLUGIN_ROOT}/skills/create/*)` が、`skills/create/references/*.md` に及ぶかを、確かめた。

結果（2026-11-29）: 及ぶ。変更しない。`claude -p` で、`create` を呼べない状態では 2 ファイルとも拒否され、呼べる状態では確認なしで読めた。対話セッションでの確認は、していない。

確かめた手順:
1. `claude --plugin-dir plugins\html-report` で `create` を実行し、`references/` の読み込みで確認が出るかを見る。
2. 出たら、`allowed-tools` を `Read(${CLAUDE_PLUGIN_ROOT}/skills/create/**)` に直し、`tests/test_plugin.py:490` のテストも合わせる。
3. 出なければ、変更しない。

## 項目 7: 版の検査

変更: `tests/check_html.py` の `record.get("version") != 1` を、真偽値を除く判定にする（`type(v) is not int or v != 1`）。

確認: `tests/test_check_html.py` に、`"version": true` の記録が「version が 1 でない」と報告されるテストを足し、先に失敗することを確かめてから直す。

## 対象外
- 項目 5（パス検査のテスト）と項目 8（引数の順序）。
- 手順書の文章を短くすること。点検では、削れる冗長を見つけていない。

## 進み具合

| 項目 | 状態 |
|---|---|
| 1・2・3・4・7 | 実装済み。pytest 195 件と ruff が通る |
| 6 | 確認済み。`claude -p` で、`create` を呼べる状態では `dom-check.js` と `references/materials.md` が確認なしで読め、呼べない状態では両方拒否された。変更なし。対話セッションでは未確認 |

## 着手の順
1. 項目 4（独立。機械的）
2. 項目 7（テストを先に書く）
3. 項目 1（項目 2 の判断に関係しない）
4. 項目 3
5. 項目 2（決定のあと）
6. 項目 6（確認済み。変更なし）

各項目のあと、`.venv/Scripts/python -m pytest` と `ruff check .`・`ruff format --check .` が通ること。
