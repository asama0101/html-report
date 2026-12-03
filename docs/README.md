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

## 実装計画（どの順で作るか）
| 文書 | 内容 |
|---|---|
| plans/own-design-guide.md | デザイン指針の自前化（artifact-design への依存をやめる） |
