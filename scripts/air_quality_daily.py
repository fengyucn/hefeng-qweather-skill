#!/usr/bin/env python3
"""
查询逐日空气质量预报(固定3天)
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询逐日空气质量预报(固定3天)")
    parser.add_argument("--location", required=True, help="经纬度坐标,格式: 纬度,经度")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if "," not in args.location:
        print("错误: location 格式应为 纬度,经度", file=sys.stderr)
        sys.exit(1)

    try:
        lat_str, lon_str = [part.strip() for part in args.location.split(",", 1)]
        lat, lon = float(lat_str), float(lon_str)
    except ValueError:
        print("错误: 无法解析经纬度", file=sys.stderr)
        sys.exit(1)

    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        print("错误: 经纬度超出有效范围", file=sys.stderr)
        sys.exit(1)

    result = api.request(
        f"airquality/v1/daily/{lat:.2f}/{lon:.2f}",
        {"lang": args.lang},
    )
    if not result:
        print("错误: 获取空气质量预报失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    days = result.get("days", [])
    print(f"\n📍 {args.location} - 3天空气质量预报")
    print("=" * 60)

    for day in days:
        indexes = day.get("indexes", [])
        index = indexes[0] if indexes else {}
        print(
            f"\n📅 {day.get('forecastStartTime', '')} ~ {day.get('forecastEndTime', '')}"
        )
        print(
            f"   {index.get('name', index.get('code', 'AQI'))}: "
            f"{index.get('aqiDisplay', index.get('aqi', '--'))} ({index.get('category', '--')})"
        )
        primary = index.get("primaryPollutant") or {}
        if primary:
            print(f"   首要污染物: {primary.get('name', primary.get('code', '--'))}")


if __name__ == "__main__":
    main()