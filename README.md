# image-workspace

SVG を正（マスター）とする、Web／SNS 用画像の制作ワークスペース。
AI エージェントと管理者（Illustrator が使える人間）が、同じファイルを往復して編集できることを目的に設計した。

印刷チラシ・初学者向け運用は flyer-workspace の担当。こちらは管理者向けに絞り、ブラウザ上のレビュー UI や自然言語だけの案内といった層は持たない。

## 設計判断

- **正は SVG**：テキスト（XML）なので AI エージェントが直接編集でき、Illustrator もネイティブに開ける。HTML/CSS は Illustrator と往復できないため採用しない
- **テキストは `<text>` のまま保持**：アウトライン化すると両側とも編集できなくなる。フォントは同梱フォントのみを使う
- **キャンバス＝書き出し px**：SVG の 1 unit = 1px。viewBox と width/height を一致させ、書き出しは寸法ぴったりを機械確認する
- **レンダラは resvg**：単体バイナリで SVG→PNG を高速・正確に出力する。`tools/setup.sh` で `tools/bin/` へ取得する（OS には何も入れない）
- **フォントはローカル専用**：実行環境にデザインフォントがある前提にしない。フォントは `fonts/` に置く（サブフォルダ可）が、ライセンスと容量の都合で **Git には絶対に入れない**（.gitignore で遮断済み）。既定フォントは Noto Sans JP（`tools/setup.sh` が取得、OFL ライセンス）
- **成果物も Git 管理外**：案件の SVG・素材・書き出し物は `projects/` で作り、使う時だけ利用先へ持ち出す。このリポジトリに残すのはテンプレート・ツール・ドキュメントだけとし、**リポジトリ自体はいつ公開しても問題ない状態**を保つ
- **細かい文字組みは対象外**：ピンのような固定レイアウト（大きな見出し＋写真＋ロゴ）が前提。SVG の弱点である自動折り返しの弱さは、この用途では実害が小さい

## 構成

```text
image-workspace/
├── README.md        # 本書
├── RULES.md         # 制作・往復ルール（エージェント向け）
├── fonts/           # フォント置き場（Git 管理外・ローカル専用、サブフォルダ可）
├── tools/
│   ├── setup.sh     # resvg とフォントの取得（Linux x86_64）
│   └── render.py    # SVG→PNG 書き出し＋寸法検証 CLI
├── templates/       # サイズ別テンプレート（プレースホルダ入り）
│   ├── pin-1000x1500.svg      # Pinterest ピン
│   ├── ogp-1200x630.svg       # OGP／記事アイキャッチ
│   ├── square-1080x1080.svg   # SNS 正方形
│   ├── thumb-1280x720.svg     # YouTube サムネイル
│   └── devto-1000x420.svg     # Dev.to カバー
├── tests/
│   └── illustrator-roundtrip.svg  # Illustrator 往復テスト用
└── projects/        # 案件置き場（Git 管理外。成果物はここで作り、使う時だけ持ち出す）
```

## 使い方

初回セットアップ（開発VM等の Linux 環境）：

```bash
bash tools/setup.sh
```

書き出し：

```bash
python3 tools/render.py templates/pin-1000x1500.svg --out out.png
# 出力の実寸（px）を検証し、期待サイズと一致すれば PASS を表示する
```

案件の始め方：`projects/<案件名>/` を作り、テンプレートをコピーして編集する。素材画像は案件フォルダ内の `assets/` に置き、SVG から相対参照する。`projects/` の中身は Git 管理外なので、完成した SVG を継続利用する場合は利用先（対象のリポジトリ等）へ持ち出してそちらで管理する。

## Illustrator 往復の手順と確認事項

1. `tests/illustrator-roundtrip.svg` を Illustrator で開く
2. タイトル文字列を書き換え、図形を少し動かす
3. SVG として保存する（**フォントはアウトライン化しない**／テキストはテキストのまま）
4. 保存された SVG をこのリポジトリに戻し、`tools/render.py` で書き出す
5. 確認ポイント：書き換えた文字が PNG に反映されること／戻ってきた SVG のテキストが引き続き `<text>` として編集できること／レイヤー（`<g id>`）の名前が保たれていること

この往復が成立すれば、以後の案件は「エージェントが SVG を編集 → 人間が Illustrator で仕上げ → SVG で戻す → エージェントが続きを編集」の循環で回せる。

## Windows で使う場合

resvg には Windows ビルドもある。`tools/bin/` に Windows 用 `resvg.exe` を置けば `render.py` はそのまま動く（未検証）。
