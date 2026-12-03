#!/usr/bin/env python3
"""
查询每日天气预报(1-10天)
"""

import argparse
import json
import sys

from qweather_api import api, parse_days


def main():
    parser = argparse.ArgumentParser(description="查询每日天气预报(1-10天)")
    parser.add_argument("--city", required=True, help="城市名称(必需)")
    parser.add_argument("--days", default="3d", help="预报天数(1-10,如3d/7d/10d,默认3d)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    days = parse_days(args.days)
    if days is None:
        sys.exit(1)

    coords = api.get_city_location(args.city, return_coords=True)
    if not coords:
        print(f"错误: 未找到城市 '{args.city}' 的位置信息", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"weather/v1/daily/{lat}/{lon}",
        {"days": days, "lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取天气数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    daily = result.get("days", [])
    print(f"\n📍 {args.city} - {days}天天气预报")
    print("=" * 60)

    for day in daily:
        daytime = day.get("daytime", {})
        nighttime = day.get("nighttime", {})
        temp_min = day.get("temperatureMin", {}).get("value", "--")
        temp_max = day.get("temperatureMax", {}).get("value", "--")
        wind = daytime.get("wind", {})
        humidity = daytime.get("humidity")
        humidity_text = (
            f"{round(humidity * 100)}%"
            if isinstance(humidity, (int, float))
            else "--"
        )

        print(f"\n📅 {day.get('forecastStartTime', '')}")
        print(
            f"   白天: {daytime.get('condition', {}).get('text', '--')} | "
            f"夜间: {nighttime.get('condition', {}).get('text', '--')}"
        )
        print(f"   温度: {temp_min}~{temp_max}°C")
        print(
            f"   风向: {wind.get('direction', {}).get('compass', '--')} | "
            f"风力: {wind.get('scale', '--')}级"
        )
        print(f"   湿度: {humidity_text}")


if __name__ == "__main__":
    main()