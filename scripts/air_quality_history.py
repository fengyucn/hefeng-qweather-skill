#!/usr/bin/env python3
"""
查询最近10天历史空气质量

注意：官方已将 /v7/historical/air 标记为弃用且未提供替代接口。
"""

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询最近10天历史空气质量(官方已弃用)")
    parser.add_argument("--city", required=True, help="城市名称(必需)")
    parser.add_argument("--days", type=int, default=10, help="天数(1-10,默认10)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not 1 <= args.days <= 10:
        print("错误: days 必须在 1-10 之间", file=sys.stderr)
        sys.exit(1)

    location_id = api.get_city_location(args.city)
    if not location_id:
        print(f"错误: 未找到城市 '{args.city}' 的位置信息", file=sys.stderr)
        sys.exit(1)

    beijing_now = datetime.now(tz=timezone.utc) + timedelta(hours=8)
    results = {}

    for offset in range(args.days, 0, -1):
        target_date = (beijing_now - timedelta(days=offset)).strftime("%Y%m%d")
        result = api.request(
            "v7/historical/air",
            {"location": location_id, "date": target_date, "lang": args.lang},
        )
        results[target_date] = result or {"error": "request failed"}

    if args.raw:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    print(f"\n⚠️  {args.city} - 最近 {args.days} 天历史空气质量（官方已弃用）")
    print("=" * 60)

    for date, data in results.items():
        if "error" in data:
            print(f"\n📅 {date}: 获取失败 ({data['error']})")
            continue
        now = data.get("airNow", data.get("now", {}))
        print(
            f"\n📅 {date}: AQI {now.get('aqi', '--')} "
            f"({now.get('category', '--')}) | 首要污染物: {now.get('primary', '--')}"
        )


if __name__ == "__main__":
    main()