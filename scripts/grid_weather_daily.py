#!/usr/bin/env python3
"""
查询指定坐标的每日天气预报(格点兼容别名)
"""

import argparse
import json
import sys

from qweather_api import api, parse_days


def main():
    parser = argparse.ArgumentParser(description="查询指定坐标的每日天气预报")
    parser.add_argument("--location", required=True, help="经纬度坐标,如 116.41,39.92")
    parser.add_argument("--days", default="3d", help="预报天数(1-10,如3d/7d/10d)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    days = parse_days(args.days)
    if days is None:
        sys.exit(1)

    coords = api.get_coords(args.location)
    if not coords:
        print(f"错误: 无法解析坐标 '{args.location}'", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"weather/v1/daily/{lat}/{lon}",
        {"days": days, "lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取每日天气预报失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    daily = result.get("days", [])
    print(f"\n📍 坐标 {lat},{lon} - {days}天天气预报")
    print("=" * 60)

    for day in daily:
        daytime = day.get("daytime", {})
        nighttime = day.get("nighttime", {})
        temp_min = day.get("temperatureMin", {}).get("value", "--")
        temp_max = day.get("temperatureMax", {}).get("value", "--")
        print(f"\n📅 {day.get('forecastStartTime', '')}")
        print(
            f"   白天: {daytime.get('condition', {}).get('text', '--')} | "
            f"夜间: {nighttime.get('condition', {}).get('text', '--')}"
        )
        print(f"   温度: {temp_min}~{temp_max}°C")


if __name__ == "__main__":
    main()