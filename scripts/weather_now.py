#!/usr/bin/env python3
"""
查询实时天气
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询实时天气数据")
    parser.add_argument("--city", help="城市名称")
    parser.add_argument("--location", help="LocationID 或“经度,纬度”")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not args.location and not args.city:
        print("错误: 必须提供 --city 或 --location 其中之一", file=sys.stderr)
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
        f"weather/v1/current/{lat}/{lon}",
        {"lang": args.lang, "localTime": "true"},
    )
    if not result:
        print("错误: 获取天气数据失败", file=sys.stderr)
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

    print(f"\n📍 {args.city or args.location}")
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