#!/usr/bin/env python3
"""
在指定坐标范围内搜索POI
"""

import argparse
import json
import sys

from qweather_api import api


POI_TYPES = {
    "scenic": "景点",
    "TSTA": "潮汐站点",
}


def main():
    parser = argparse.ArgumentParser(description="在指定坐标范围内搜索POI")
    parser.add_argument("--location", required=True, help="中心点坐标,格式: 经度,纬度")
    parser.add_argument("--poi-type", required=True, choices=["scenic", "TSTA"], help="POI类型")
    parser.add_argument("--radius", type=int, default=5, help="搜索半径(公里,1-50,默认5)")
    parser.add_argument("--number", type=int, default=10, help="返回数量(1-20,默认10)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not 1 <= args.radius <= 50:
        print("错误: radius 必须在 1-50 公里之间", file=sys.stderr)
        sys.exit(1)
    if not 1 <= args.number <= 20:
        print("错误: number 必须在 1-20 之间", file=sys.stderr)
        sys.exit(1)
    if "," not in args.location:
        print("错误: location 格式应为 经度,纬度", file=sys.stderr)
        sys.exit(1)

    try:
        lon_str, lat_str = [part.strip() for part in args.location.split(",", 1)]
        lon, lat = float(lon_str), float(lat_str)
    except ValueError:
        print("错误: 无法解析经纬度", file=sys.stderr)
        sys.exit(1)

    if not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
        print("错误: 经纬度超出有效范围", file=sys.stderr)
        sys.exit(1)

    result = api.request(
        "geo/v2/poi/range",
        {
            "location": f"{lon:.2f},{lat:.2f}",
            "type": args.poi_type,
            "radius": args.radius,
            "number": args.number,
            "lang": args.lang,
        },
    )
    if not result:
        print("错误: 范围搜索POI失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    pois = result.get("poi", [])
    print(f"\n📍 {args.location} - {args.radius}公里内{POI_TYPES[args.poi_type]}")
    print("=" * 60)

    for poi in pois:
        print(
            f"📌 {poi.get('name', '')} ({poi.get('type', '')}) - "
            f"{poi.get('adm1', '')}{poi.get('adm2', '')} | ID: {poi.get('id', '')}"
        )


if __name__ == "__main__":
    main()