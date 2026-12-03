状態: 採用

# 0002 デザインの指針をプラグインに持ち、artifact-design に頼らない

## 背景
create は、デザインの指針を `artifact-design` スキル（Claude Code に同梱）から読んでいた。別の PC の Claude Code では、このスキルが一覧になく、create が手順1で止まった（2026-12-04）。

## 決定
デザインの指針を `plugins/html-report/skills/create/references/design.md` に持つ。create の環境の確認は、OS と Playwright MCP の 2 つにする。doctor も `artifact-design` を点検しない。

## 理由
- どの PC でも、同じ指針でレポートが作れる。
- 指針が 1 つで、出来上がりが PC で変わらない。
- スキルの本文はプラグインに含まれず、写すこともできない。`design.md` は、このプラグインの HTML（PC 幅 1280px、システムフォント、1 ファイル完結）に必要な作法を、新しく書いた。

## 採らなかった案
- あれば `artifact-design`、なければ自前の指針: 指針が 2 系統になり、PC で出来が変わる。判定とテストも増える。
- doctor の案内だけ直す: 別の PC では、スキルが入るまで作れないまま。

## 結果
Claude Code 側のデザイン指針が良くなっても、追従しない。必要になったら、`design.md` を直す。
