# 🇯🇵 日本株ポートフォリオチーム

Claude Agent SDKで構築したマルチエージェントシステムです。毎日最新情報を収集し、日本株の最適なポートフォリオを自動提案します。

## チーム構成

```
オーケストレーター (CIO)
├── 📡 news-collector      - 最新市場情報の収集
├── 📊 market-analyst      - 市場トレンド分析
├── 🔍 stock-screener      - 有望銘柄のスクリーニング
└── 💼 portfolio-optimizer - 最適ポートフォリオの構築
```

## セットアップ

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# APIキーの設定
cp .env.example .env
# .env を編集して ANTHROPIC_API_KEY を設定
```

## 使い方

### 今すぐ分析を実行

```bash
python main.py
```

### 毎日自動実行（毎朝8:00 JST）

```bash
# スケジューラーを起動
python scheduler.py

# 起動直後に1回実行してからスケジュール待機
python scheduler.py --now
```

## 出力

分析レポートは `reports/` ディレクトリに保存されます：

```
reports/
└── portfolio_report_2026-03-08.md
```

### レポート構成

1. **エグゼクティブサマリー** - 市場環境と推奨の要約
2. **市場概況** - 主要指数・セクター動向・マクロ環境
3. **投資テーマと機会** - 注目テーマ
4. **推奨ポートフォリオ** - コア/サテライト銘柄と配分
5. **リスク要因** - 短期・中期リスク
6. **注目イベント** - 今後の重要スケジュール
7. **アクションプラン** - 今週の具体的アクション

## アーキテクチャ

```
main.py              - オーケストレーター（CIO役）
agents/
  __init__.py
  definitions.py     - 各専門エージェントの定義
scheduler.py         - 日次スケジューラー
reports/             - 生成されたレポートの保存先（自動作成）
```

各エージェントは `WebSearch` と `WebFetch` ツールを使って最新情報にアクセスし、前のエージェントの出力を受け取りながら分析を深めます。
