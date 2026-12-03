# docs 台帳

## SPEC（今、何がどう動くべきか）
| 文書 | 内容 |
|---|---|
| spec/audit-fixes.md | 点検結果（2026-11-29）の修正 5 件と、直さない 3 件（項目 6 は確認の結果、不要） |
| spec/compare-page.md | 1 枚の比較ページで案を見比べ、案・保存先・署名とロゴをページで決める（案の選択の変更）。プレビューは枠の幅に合わせて縮小して表示する |
| spec/own-design-guide.md | artifact-design への依存をやめ、デザインの指針を `references/design.md` に持つ。環境の確認は OS と Playwright MCP の 2 つ |

## ADR（なぜそう決めたか）
| 文書 | 決定 |
|---|---|
| adr/0001-compare-page-in-playwright-browser.md | 案を Playwright のブラウザの比較ページで開き、決定を `window.__handoff` で読む |
| adr/0002-own-design-guide.md | デザインの指針を `references/design.md` に持ち、artifact-design に頼らない |
