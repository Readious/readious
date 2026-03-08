"""
日本株ポートフォリオチーム - メインオーケストレーター

専門エージェントチームを統括し、毎日の日本株分析と
最適ポートフォリオ提案を自動生成します。
"""

import anyio
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    SystemMessage,
    query,
)

from agents import PORTFOLIO_TEAM_AGENTS

load_dotenv()

REPORTS_DIR = Path("reports")
SYSTEM_PROMPT = """あなたは日本株ポートフォリオ管理チームのリーダー（チーフ・インベストメント・オフィサー）です。

あなたの役割：
- 専門エージェントチームを効果的に指揮する
- 各エージェントの分析結果を統合・検証する
- 投資家に価値ある洞察を提供する
- リスクと機会のバランスを適切に評価する

常に客観的・中立的な立場で分析し、具体的で実行可能な推奨を提供してください。"""


def _build_orchestrator_prompt(today: str) -> str:
    return f"""
今日は{today}です。日本株ポートフォリオチームを指揮して、本日の投資分析を実施してください。

## 実行手順

**Step 1: 情報収集**
`news-collector` エージェントを呼び出して、本日の最新市場情報を収集してください。

**Step 2: 市場分析**
`market-analyst` エージェントに収集された情報を渡し、市場トレンドと投資環境を分析させてください。

**Step 3: 銘柄スクリーニング**
`stock-screener` エージェントに市場分析結果を踏まえて投資有望銘柄を選定させてください。

**Step 4: ポートフォリオ最適化**
`portfolio-optimizer` エージェントにすべての分析結果を統合させ、最適ポートフォリオを構築させてください。

## 最終レポートの形式

チーム全員の分析を統合し、以下の構成で包括的なレポートを作成してください：

---
# 🇯🇵 日本株ポートフォリオレポート
**作成日**: {today}

## 📊 エグゼクティブサマリー
3-5行で本日の市場環境と推奨ポートフォリオの核心を要約

## 🌏 市場概況
### 主要指数
### セクター動向
### マクロ環境

## 🔍 投資テーマと機会
本日注目すべき投資テーマ（2-3テーマ）

## 💼 推奨ポートフォリオ
### コア保有銘柄
### サテライト銘柄
### キャッシュ比率

## ⚠️ リスク要因
### 短期リスク
### 中期リスク

## 📅 今後の注目イベント
今後2-4週間の重要イベント・指標発表

## 💡 アクションプラン
今週実施すべき具体的なアクション
---

各エージェントを順番に呼び出し、前のエージェントの出力を次のエージェントに渡してください。"""


async def run_portfolio_analysis() -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    REPORTS_DIR.mkdir(exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  🇯🇵 日本株ポートフォリオチーム")
    print(f"  📅 分析日: {today}")
    print(f"{'='*60}\n")
    print("エージェントチームを起動中...\n")

    result_text = ""
    session_id = None

    async for message in query(
        prompt=_build_orchestrator_prompt(today),
        options=ClaudeAgentOptions(
            allowed_tools=["Agent", "WebSearch", "WebFetch"],
            agents=PORTFOLIO_TEAM_AGENTS,
            system_prompt=SYSTEM_PROMPT,
            model="claude-opus-4-6",
            max_turns=60,
        ),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.session_id
            print(f"セッションID: {session_id}\n")

        if isinstance(message, ResultMessage):
            result_text = message.result
            _print_and_save_report(result_text, today)

    return result_text


def _print_and_save_report(report: str, today: str) -> None:
    print("\n" + "=" * 60)
    print("  📊 分析完了 - 最終レポート")
    print("=" * 60 + "\n")
    print(report)

    report_path = REPORTS_DIR / f"portfolio_report_{today}.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"\n✅ レポートを保存しました: {report_path}")


if __name__ == "__main__":
    anyio.run(run_portfolio_analysis)
