#!/usr/bin/env python3
"""
查询指定坐标的实时天气(格点兼容别名)
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询指定坐标的实时天气")
    parser.add_argument("--location", required=True, help="经纬度坐标,如 116.41,39.92")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    coords = api.get_coords(args.location)
    if not coords:
        print(f"错误: 无法解析坐标 '{args.location}'", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"weather/v1/current/{lat}/{lon}",
        {"lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取实时天气数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    condition = result.get("condition", {})
    temperature = result.get("temperature", {})
    wind = result.get("wind", {})
    humidity = result.get("humidity")
    humidity_text = f"{round(humidity * 100)}%" if isinstance(humidity, (int, float)) else "--"
    pressure = result.get("pressure", {})
    visibility = result.get("visibility", {})

    print(f"\n📍 坐标: {lat},{lon}")
    print("=" * 60)
    print(f"🌡️  温度: {temperature.get('value', '--')}{temperature.get('unit', '')}")
    print(f"☁️  天气: {condition.get('text', '--')}")
    print(f"💨 风向: {wind.get('direction', {}).get('compass', '--')}")
    print(f"🌪️  风力: {wind.get('scale', '--')}级")
    print(f"💧 湿度: {humidity_text}")
    print(f"🔽 气压: {pressure.get('value', '--')}{pressure.get('unit', '')}")
    print(f"👁️  能见度: {visibility.get('value', '--')}{visibility.get('unit', '')}")
    if result.get("validTime"):
        print(f"🕐 数据时间: {result['validTime']}")


if __name__ == "__main__":
    main()