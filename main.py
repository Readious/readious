"""
日本株ポートフォリオチーム - メインオーケストレーター

Anthropic APIを使ったマルチエージェントパイプライン。
4つの専門エージェントが順番に分析を行い、最適ポートフォリオを提案します。
"""

import os
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from agents import (
    NEWS_COLLECTOR_PROMPT,
    MARKET_ANALYST_PROMPT,
    STOCK_SCREENER_PROMPT,
    PORTFOLIO_OPTIMIZER_PROMPT,
    ORCHESTRATOR_SYSTEM,
)

load_dotenv()

MODEL = "claude-opus-4-6"
REPORTS_DIR = Path("reports")

WEB_SEARCH_TOOLS = [
    {"type": "web_search_20260209", "name": "web_search"},
    {"type": "web_fetch_20260209", "name": "web_fetch"},
]


def run_agent(client: anthropic.Anthropic, name: str, system: str, prompt: str) -> str:
    """エージェントを実行し、最終テキストを返す"""
    print(f"  → {name} 起動中...")
    messages = [{"role": "user", "content": prompt}]

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=8096,
            thinking={"type": "adaptive"},
            system=system,
            tools=WEB_SEARCH_TOOLS,
            messages=messages,
        )

        # ツール使用ループ
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_result":
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.tool_use_id,
                        "content": block.content,
                    })
            if tool_results:
                messages.append({"role": "user", "content": tool_results})
            continue

        # 完了 - テキストを返す
        text = ""
        for block in response.content:
            if hasattr(block, "text"):
                text += block.text
        print(f"  ✓ {name} 完了")
        return text


def run_portfolio_analysis() -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    REPORTS_DIR.mkdir(exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  🇯🇵 日本株ポートフォリオチーム")
    print(f"  📅 分析日: {today}")
    print(f"{'='*60}\n")

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    # Step 1: 情報収集
    print("📡 Step 1/4: 情報収集")
    news = run_agent(
        client,
        "news-collector",
        NEWS_COLLECTOR_PROMPT,
        f"今日は{today}です。日本株市場の最新情報を収集してください。",
    )

    # Step 2: 市場分析
    print("\n📊 Step 2/4: 市場分析")
    analysis = run_agent(
        client,
        "market-analyst",
        MARKET_ANALYST_PROMPT,
        f"以下の市場情報をもとに分析を行ってください。\n\n{news}",
    )

    # Step 3: 銘柄スクリーニング
    print("\n🔍 Step 3/4: 銘柄スクリーニング")
    stocks = run_agent(
        client,
        "stock-screener",
        STOCK_SCREENER_PROMPT,
        f"以下の市場分析をもとに投資有望銘柄を選定してください。\n\n{analysis}",
    )

    # Step 4: ポートフォリオ最適化
    print("\n💼 Step 4/4: ポートフォリオ最適化")
    portfolio = run_agent(
        client,
        "portfolio-optimizer",
        PORTFOLIO_OPTIMIZER_PROMPT,
        f"以下のチーム分析結果を統合して最適ポートフォリオを構築してください。\n\n## 市場情報\n{news}\n\n## 市場分析\n{analysis}\n\n## 候補銘柄\n{stocks}",
    )

    # 最終レポート生成
    print("\n📝 最終レポート作成中...")
    final_report = client.messages.create(
        model=MODEL,
        max_tokens=8096,
        system=ORCHESTRATOR_SYSTEM,
        messages=[{
            "role": "user",
            "content": f"""以下の4チームの分析結果を統合し、最終投資レポートを作成してください。

## 市場情報（news-collector）
{news}

## 市場分析（market-analyst）
{analysis}

## 候補銘柄（stock-screener）
{stocks}

## 推奨ポートフォリオ（portfolio-optimizer）
{portfolio}

---
以下の形式でレポートをまとめてください：

# 🇯🇵 日本株ポートフォリオレポート
**作成日**: {today}

## 📊 エグゼクティブサマリー

## 🌏 市場概況
### 主要指数
### セクター動向
### マクロ環境

## 🔍 注目投資テーマ

## 💼 推奨ポートフォリオ
### コア保有銘柄
### サテライト銘柄
### キャッシュ比率

## ⚠️ リスク要因

## 📅 今後の注目イベント

## 💡 アクションプラン"""
        }],
    )

    report_text = ""
    for block in final_report.content:
        if hasattr(block, "text"):
            report_text += block.text

    # 保存・表示
    print("\n" + "=" * 60)
    print("  📊 分析完了 - 最終レポート")
    print("=" * 60 + "\n")
    print(report_text)

    report_path = REPORTS_DIR / f"portfolio_report_{today}.md"
    report_path.write_text(report_text, encoding="utf-8")
    print(f"\n✅ レポートを保存しました: {report_path}")

    return report_text


if __name__ == "__main__":
    run_portfolio_analysis()
