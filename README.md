# html-report

依頼と素材ファイルから、デザインされた HTML レポートを 1 ファイルで作る Claude Code プラグイン。CSV やメモをもとに、読み手に合わせたレポートを作りたい人向け。

```
/html-report:create 先月の売上 CSV（C:\data\sales.csv）を、経営会議向けのレポートにして
```

<img src="docs/images/overview.svg" alt="全体の流れ。依頼文と素材ファイルを create に渡すと、質問、案ごとの生成、全案の検証、比較ページでの案の選択の順に進む。デザインの異なる完成版が 2〜3 案できて、選んだ案の HTML レポートだけが保存先に残る" width="800">

## 機能

外部の CDN・Web フォント・画像を読み込まないので、作ったレポートはファイル単体で開ける。

| 項目 | できること | できないこと |
|---|---|---|
| 出力 | 1 ファイルで完結する HTML を作る。作り直しの記録を HTML に入れる。 | PDF・PowerPoint の生成、既存 HTML の編集、完成後の修正支援。 |
| 表示 | PC の画面（幅 1280px）で読める形にする。 | スマートフォン表示と印刷。 |
| 構成 | 縦に続く 1 つのレポートを作る。 | 複数ページのサイトとフォーム送信。 |
| 大きな CSV | 1000 行超は、集計・要約を載せる。 | 1000 行超の全件掲載。 |

スキルは 3 つ。

- `/html-report:create`: レポートを作る。11 の手順で進む。
- `/html-report:template`: 署名（作成者名・部署）とロゴを、テンプレートとして登録・一覧・削除する。登録したものは、`create` が選んで使う。
- `/html-report:doctor`: 環境を点検する。何も変更しない（Playwright がファイルを作ることはある）。`[NG]` の次の行に対処が出る。

## 導入方法

次がそろっていること。

- Windows 11（Windows 専用）、Claude Code（動作確認は 2.1.328）
- Playwright MCP（ブラウザを操作して、作った HTML を確かめる部品。手順 2 で入れる）
- Node.js 20 以上（動作確認は 24.13.1）、Chrome または Edge
- ネットワーク接続（Playwright MCP の取得と、`/html-report:doctor` の最新バージョンの確認に使う）
- `artifact-design` スキル（Claude Code に同梱。`/skills` の一覧にあること）
- 任意: Python 3（1000 行超の CSV の集計と、XLSX・PPTX の読み取り。XLSX は `openpyxl`、PPTX は `python-pptx` が要る。`pip install openpyxl python-pptx` で入れる。版は固定しない。読めなくなったときは、この行を見直す。Python の実行は、そのつど承認が要る）、`dataviz`・`artifact-diagramming` スキル（グラフと図の指針）、Git（オフライン導入の clone）

### 1. プラグインを入れる

Claude Code の中で実行する。

```
/plugin marketplace add asama0101/html-report
/plugin install html-report@html-report
```

### 2. Playwright MCP を入れる

`playwright` がすでに登録されていると、登録コマンドは「already exists」で失敗する。次の順に、Git Bash で実行する。

1. 登録を確かめる。
   ```
   claude mcp list
   ```
   `playwright` の行に `--allow-unrestricted-file-access` があれば、この手順は要らない。行がなければ 3 へ。フラグがない、または `@latest` で登録済みで版を固定したいときは、2 へ。
2. 登録を外す。
   > **警告:** `playwright` の登録が消える。3 で登録し直せば戻る。ほかの引数を付けていたときは、先に `claude mcp list` の行を控える。
   ```
   claude mcp remove -s user playwright
   ```
3. 登録する。`--allow-unrestricted-file-access` は、作った HTML を `file://` で開くために必要。Edge だけのときは、末尾に `--browser msedge` を足す。
   ```
   claude mcp add -s user playwright -- npx @playwright/mcp@0.0.84 --allow-unrestricted-file-access --output-dir "$TEMP/playwright-mcp"
   ```
4. Claude Code を再起動する。

動作を確かめた版は 0.0.84。比較ページは、このブラウザのウィンドウで開く。保存先の「参照…」は、PowerShell でフォルダ選択のウィンドウを開く（実行の確認が出ることがある）。ほかの版でも動くことがあるが、確かめていない。`$TEMP` は、Git Bash で一時フォルダのパスになる。ほかのシェルでは、`--output-dir` の値を、一時フォルダの絶対パス（例: `C:\Users\<名前>\AppData\Local\Temp\playwright-mcp`）に置き換える。

### 3. 環境を点検する

```
/html-report:doctor
```

### 更新

`/html-report:doctor` が新しい版を知らせたら、次を実行して、Claude Code を開き直す。

```
/plugin marketplace update html-report
/plugin update html-report@html-report
```

### アンインストール

> **警告:** プラグインをアンインストールすると、登録したテンプレート（署名とロゴ）が消え、戻せない。残したいときは、先に `/html-report:template` で内容を控える。作ったレポートの HTML は残る。

## 使い方

依頼文に目的と素材のパスを書くと、レポートが 1 つ保存される。案は作業フォルダに作り、検証のあと、比較ページ 1 枚で見比べる。比較ページは Playwright のブラウザのウィンドウで開き、案・署名とロゴの表示・保存先を、そこで選んで保存する。保存先は、依頼文に書かなければ、Claude Code を起動したフォルダ（保存先の入力欄の初期値）。同名のファイルがあるときは、上書きせず `-2`、`-3` と連番を付ける。案を `file://` で開く検証では、`browser_navigate` の確認が出る。承認すると進む。

<img src="docs/images/flow.svg" alt="create の流れ。環境と素材、要件の確定、案の生成と保存、検証、選択と照合、後始末と報告の順に進む。選択で「作り直す」を押すと、案の生成に戻る" width="800">

署名とロゴは、`/html-report:template` で、名前を付けて登録できる（ロゴは PNG・JPEG・WebP で 20 KB まで）。登録があると、`create` が使うかを聞き、比較ページで、署名とロゴの表示を別々に選ぶ。

依頼文に作成者名・部署・作成日を書くと、レポートの先頭か末尾に署名を入れる。作り直すときは、記録の署名を引き継ぐ（依頼文に署名があれば、依頼文を優先する）。

素材は、CSV・Markdown・テキスト・画像（PNG・JPG）・PDF・XLSX・PPTX・HTML を読める。XLSX・PPTX は Python のライブラリが要る（導入方法の任意の項目）。上にない形式は、読めるか試す。

> **警告:** 最後の段階で、選ばれなかった案が作業フォルダから削除され、元に戻せない。保存先には作られず、残らない。残したい案は、先に選んで保存する。

要件の確定では、分からない項目だけを聞く。

<img src="docs/images/ask.svg" alt="要件を聞くときの動作。依頼文と素材から分かる項目は聞かず、分からない項目だけを選択式で聞く。素材に根拠のない必須項目は、内容を伝える、項目を外す、「素材なし」と書いて載せる、の 3 つから選ぶ。要件のまとめを見せ、「このまま作る」と答えると HTML を作る。「直す」と答えると、まとめを書き直す。質問ツールが使えない実行では、文章で出して止まる" width="800">

検証では、作業フォルダの全案を開いて確かめる。

<img src="docs/images/verify.svg" alt="全案の検証と、選んだ案の照合。全案は、崩れがないこと、外部へのリクエストがないこと、危険な属性や要素と CSP の違いがないことを確かめる。選んだ案は、必須の内容、章の順序、読み手、目的、結論の位置、分量、出典と未確定事項、記録の 8 点を照合する。合わない点は、崩れ、安全の検査、照合のそれぞれ最大 3 回まで直す" width="800">

比較ページの「作り直す」で全案を作り直すが、これは初版の選び直しで、完成後の修正支援ではない。

完成後の修正は、Claude に直接頼む。HTML には作り直しの記録（要件のまとめと、選んだ案のデザイン方向）が入っている。前回の HTML と素材を create に渡して作り直しを頼むと、同じ要件とデザイン方向で 1 案だけ作る。素材のファイルは記録に入らないので、作り直すときは素材をもう一度渡す。見た目は完全には一致しない。直接頼んで直した内容は、記録に反映されないので、「記録も合わせて直して」と頼む。HTML を共有すると、ソースを見た相手に、要件のまとめが見える。署名の名前も見える。

終わると、次の形で完了報告が出る。

```
保存先: C:\work\2026-11-10-先月の売上.html
選んだ案: 紺と白の落ち着いた案（全 3 案）。
要件との照合: 必須の内容 3 件をすべて載せた。分量は、指定 2 画面に対して 2.4 画面。
直すとき: 「記録も合わせて直して」と頼む。
```

素材の内容（機密情報を含む）は HTML にそのまま入る。共有する前に確かめる。

## 困ったとき

### 「使えないもの」が伝えられ、HTML が作られない
OS・Playwright MCP・`artifact-design` のどれかが使えない。`/html-report:doctor` を実行し、`→` の行に従う。

### 検証で、作業フォルダの HTML を `file://` で開けず止まる
`claude mcp list` で、`playwright` の行に `--allow-unrestricted-file-access` があるか確かめる。なければ、導入方法の手順 2 をやり直す。

### 検証で、ページの読み込みが 30 秒で終わらず止まる
案の HTML は作業フォルダにあるが、検査していないので開かない。`create` が伝えた削除のコマンドでファイルを消し、もう一度 `create` を実行する。

## ライセンス

[MIT License](LICENSE)
