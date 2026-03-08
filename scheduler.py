"""
日本株ポートフォリオチーム - 日次スケジューラー

毎日指定した時刻に自動的にポートフォリオ分析を実行します。
デフォルト: 毎朝8:00 JST（日本市場の寄り付き前）
"""

import sys
import schedule
import time
import anyio
from datetime import datetime

from main import run_portfolio_analysis

# 実行時刻の設定（JST）
RUN_TIME = "08:00"


def job():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[{now}] 定時実行開始...")
    try:
        anyio.run(run_portfolio_analysis)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 分析完了")
    except Exception as e:
        print(f"[ERROR] 分析中にエラーが発生しました: {e}")


def main():
    # 引数でオプション指定
    run_now = "--now" in sys.argv

    print(f"📅 日本株ポートフォリオチーム スケジューラー")
    print(f"   実行時刻: 毎日 {RUN_TIME} JST")
    print(f"   停止: Ctrl+C\n")

    schedule.every().day.at(RUN_TIME).do(job)

    if run_now:
        print("--now オプション: 即時実行します\n")
        job()

    print(f"スケジューラー待機中... (次回実行: {RUN_TIME})")
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
