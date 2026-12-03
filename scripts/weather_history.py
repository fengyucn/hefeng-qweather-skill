#!/usr/bin/env python3
"""
查询最近10天历史天气
"""

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询最近10天历史天气")
    parser.add_argument("--city", help="城市名称")
    parser.add_argument("--location", help="LocationID 或“经度,纬度”")
    parser.add_argument("--days", type=int, default=10, help="天数(1-10,默认10)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--unit", default="m", choices=["m", "i"], help="单位(默认m)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not args.location and not args.city:
        print("错误: 必须提供 --city 或 --location 其中之一", file=sys.stderr)
        sys.exit(1)

    if not 1 <= args.days <= 10:
        print("错误: days 必须在 1-10 之间", file=sys.stderr)
        sys.exit(1)

    location_id = api.get_city_location(args.location or args.city)
    if not location_id:
        print(f"错误: 未找到位置 '{args.location or args.city}' 的信息", file=sys.stderr)
        sys.exit(1)

    beijing_now = datetime.now(tz=timezone.utc) + timedelta(hours=8)
    results = {}

    for offset in range(args.days, 0, -1):
        target_date = (beijing_now - timedelta(days=offset)).strftime("%Y%m%d")
        result = api.request(
            "v7/historical/weather",
            {
                "location": location_id,
                "date": target_date,
                "lang": args.lang,
                "unit": args.unit,
            },
        )
        results[target_date] = result or {"error": "request failed"}

    if args.raw:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    print(f"\n📍 {args.city or args.location} - 最近 {args.days} 天历史天气")
    print("=" * 60)

    for date, data in results.items():
        if "error" in data:
            print(f"\n📅 {date}: 获取失败 ({data['error']})")
            continue
        daily = data.get("weatherDaily", {})
        print(f"\n📅 {date}")
        print(f"   温度: {daily.get('tempMin', '--')}~{daily.get('tempMax', '--')}°C")
        print(f"   湿度: {daily.get('humidity', '--')}% | 降水: {daily.get('precip', '--')}mm")
        print(f"   气压: {daily.get('pressure', '--')}hPa")


if __name__ == "__main__":
    main()