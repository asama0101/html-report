# デザイン指針をプラグインに持つ（artifact-design への依存をやめる）

## 結論
別の PC の Claude Code には `artifact-design` スキルが入っておらず、create が手順1で止まる。依存をやめ、デザインの指針を `references/design.md` に自前で持つ。環境の確認は、OS と Playwright MCP の 2 つになる。

## 目標・非目標
- 目標: `artifact-design` なしで、どの PC でも同じ指針で create が動く。
- 非目標: 出来上がるレポートの見た目を変えること。`dataviz`・`artifact-diagramming`（任意）の扱いを変えること。
- アンチゴール: スキルの本文を写すこと（この環境から読めず、権利も不明）。公開向けの規定（Google Fonts、CDN、mermaid、公開・プレビュー）を持ち込むこと。

## 進め方の候補（2026-12-04 に A に決定）
- A 自前の指針を持つ（採用）: 指針が 1 つで、どの PC でも同じ。Claude Code 側の改善には追従しない。
- B あれば artifact-design、なければ自前: 指針が 2 系統になり、PC で出来が変わる。判定とテストも増える。
- C doctor の案内だけ直す: 別の PC では作れないまま。

## 設計
1. `plugins/html-report/skills/create/references/design.md` を新設する。このプラグインの HTML（PC 幅 1280px、システムフォント、1 ファイル完結、読み物）に必要な作法だけを、新しく書く。
   - 方向: 読み物として仕上げる（実用的で、凝りすぎない）。案ごとの違いの付け方は、`generate.md` の手順4 に残す。
   - 配色: 色のトークンを `:root` に 4〜6 個。意味の色（良い・注意・危険）は強調色と別にする。ありがちな配色の組み合わせを避ける。
   - 書体と文字組み: 日本語のシステムフォントのスタック、サイズの段階を決めて守る、行の長さ、数字の桁をそろえる。
   - レイアウト: `flex`・`grid` と `gap`、繰り返す要素の余白をそろえる、はみ出す表は自分の枠で横にスクロールする、切れた文字は不具合。
   - 要約を先に置く。状態は色だけでなく形でも示す。
   - 文言: 読み手の側から書く、能動態、短い文。
   - 組み立て: 要素を閉じる、属性は二重引用符、フォーカスの見た目、動きを減らす設定への配慮。
   - 「最初の状態で全部見える」「ダークモードは依頼があるときだけ」は、既存の「HTML の仕様」にあるので、書き直さずにそちらを指す。
2. `generate.md`（公開向けの規定を捨てた。骨組みの自作の規定だけは、「HTML の仕様」に 1 行移した）: 手順4・5 の「`artifact-design` を呼び出す」を「デザインの指針（手順4 の直前に読んだもの）に従う」に替える。references どうしはファイル名で参照できない（テストが禁じる）ので、`design.md` の名前は書かない。「`artifact-design` の指針との衝突」の節を削除する。必要な規定（骨組みの自作、CDN を使わない、公開しない）は、「HTML の仕様」と「守ること」に既にあるものだけを残す。
3. `create/SKILL.md`: 用語表・環境の判定方法・止まるとき・手順1・全体の流れから `artifact-design` を外す（3 つ→2 つ）。「使うファイル」に `design.md` を加え（手順4〜6）、手順4 に「`design.md` を読み、手順4 に従う」を書く。`design.md` の先頭には、他の references と同じ「読むとき」「何のための手順書か」を書く。
4. `doctor/SKILL.md`: 手順3 を削除し、番号を詰める。description・用語・対処の案内・出力の例も直す。create と doctor の「環境の判定方法」は同じ文面にそろえる。
5. README の前提の行と「困ったとき」、`plugin.json` の keywords、`NOTICE` の必須の行から外す。
6. テスト: `test_plugin.py` の 3 か所を新しい文面に直し、references の一覧（2 か所）に `design.md` を加え、`SKILL.md` の「使うファイル」に載ることを検査する（既存のテストが検査する）。`tests/SCENARIOS.md` の該当 2 行も直す。
7. 版は、この作業では上げない。README の図（`docs/images/`）に環境の確認の数が書かれていないか見直す。

## 検証
- `pytest`・`ruff check`・`ruff format --check` が通る。
- `grep artifact-design` が、`plugins/` と `README.md` と `tests/` で 0 件になる。
- create と doctor の「環境の判定方法」が同じ文面である。

## 決めた点
- `design.md` の中身は、新しく書き起こす。項目と粒度は上のとおり。
- 版を上げない。`dataviz`・`artifact-diagramming` は任意のまま。

## 実装者に任せる
`design.md` の文面の細部、`generate.md` に残す規定の線引き、図の見直し。
