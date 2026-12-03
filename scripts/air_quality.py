#!/usr/bin/env python3
"""
查询实时空气质量
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询实时空气质量")
    parser.add_argument("--city", required=True, help="城市名称(必需)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    coords = api.get_city_location(args.city, return_coords=True)
    if not coords:
        print(f"错误: 未找到城市 '{args.city}' 的位置信息", file=sys.stderr)
        sys.exit(1)
    lat, lon = coords.split(",")

    result = api.request(
        f"airquality/v1/current/{lat}/{lon}",
        {"lang": args.lang},
    )
    if not result:
        print("错误: 获取空气质量数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    indexes = result.get("indexes", [])
    pollutants = {item.get("code"): item for item in result.get("pollutants", [])}
    stations = result.get("stations", [])

    print(f"\n📍 {args.city} - 实时空气质量")
    print("=" * 60)

    for index in indexes:
        print(
            f"🌫️  {index.get('name', index.get('code', ''))}: "
            f"{index.get('aqiDisplay', index.get('aqi', '--'))} ({index.get('category', '--')})"
        )
        primary = index.get("primaryPollutant") or {}
        if primary:
            print(f"📊 首要污染物: {primary.get('name', primary.get('code', '--'))}")

    for code, label, unit in [
        ("pm2p5", "PM2.5", "μg/m³"),
        ("pm10", "PM10", "μg/m³"),
        ("no2", "NO2", "μg/m³"),
        ("so2", "SO2", "μg/m³"),
        ("o3", "O3", "μg/m³"),
        ("co", "CO", "mg/m³"),
    ]:
        item = pollutants.get(code)
        if item:
            concentration = item.get("concentration", {})
            print(
                f"🏭 {label}: {concentration.get('value', '--')}"
                f"{concentration.get('unit', unit)}"
            )

    if stations:
        print(f"🛰️  监测站: {', '.join(s.get('name', s.get('id', '')) for s in stations)}")


if __name__ == "__main__":
    main()