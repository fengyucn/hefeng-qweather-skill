#!/usr/bin/env python3
"""
查询指定坐标的逐小时天气预报(格点兼容别名)
"""

import argparse
import json
import sys

from qweather_api import api, parse_hours


def main():
    parser = argparse.ArgumentParser(description="查询指定坐标的逐小时天气预报")
    parser.add_argument("--location", required=True, help="经纬度坐标,如 116.41,39.92")
    parser.add_argument("--hours", default="24h", help="预报小时数(1-240,如24h/72h)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    hours = parse_hours(args.hours)
    if hours is None:
        sys.exit(1)

    coords = api.get_coords(args.location)
    if not coords:
        print(f"错误: 无法解析坐标 '{args.location}'", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"weather/v1/hourly/{lat}/{lon}",
        {"hours": hours, "lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取逐小时天气预报失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    hourly = result.get("hours", [])
    print(f"\n📍 坐标 {lat},{lon} - {hours}小时逐小时预报")
    print("=" * 60)

    for hour in hourly[:24]:
        temperature = hour.get("temperature", {})
        print(
            f"🕐 {hour.get('forecastTime', '')} | "
            f"{hour.get('condition', {}).get('text', '--')} | "
            f"{temperature.get('value', '--')}{temperature.get('unit', '')}"
        )


if __name__ == "__main__":
    main()