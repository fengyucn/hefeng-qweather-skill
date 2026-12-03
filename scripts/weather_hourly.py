#!/usr/bin/env python3
"""
查询逐小时天气预报(1-240小时)
"""

import argparse
import json
import sys

from qweather_api import api, parse_hours


def main():
    parser = argparse.ArgumentParser(description="查询逐小时天气预报(1-240小时)")
    parser.add_argument("--city", help="城市名称")
    parser.add_argument("--location", help="LocationID 或“经度,纬度”")
    parser.add_argument("--hours", default="24h", help="预报小时数(1-240,如24h/72h/168h/240h)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not args.location and not args.city:
        print("错误: 必须提供 --city 或 --location 其中之一", file=sys.stderr)
        sys.exit(1)

    hours = parse_hours(args.hours)
    if hours is None:
        sys.exit(1)

    if args.location:
        coords = api.get_coords(args.location)
    else:
        coords = api.get_city_location(args.city, return_coords=True)

    if not coords:
        print(f"错误: 未找到位置 '{args.location or args.city}' 的信息", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"weather/v1/hourly/{lat}/{lon}",
        {"hours": hours, "lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取天气数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    hourly = result.get("hours", [])
    print(f"\n📍 {args.city or args.location} - {hours}小时逐小时预报")
    print("=" * 60)

    for hour in hourly[:24]:
        temperature = hour.get("temperature", {})
        wind = hour.get("wind", {})
        print(
            f"🕐 {hour.get('forecastTime', '')} | "
            f"{hour.get('condition', {}).get('text', '--')} | "
            f"{temperature.get('value', '--')}{temperature.get('unit', '')} | "
            f"{wind.get('direction', {}).get('compass', '--')} {wind.get('scale', '--')}级"
        )


if __name__ == "__main__":
    main()