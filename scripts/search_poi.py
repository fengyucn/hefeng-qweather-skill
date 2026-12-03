#!/usr/bin/env python3
"""
搜索兴趣点(POI)
"""

import argparse
import json
import sys

from qweather_api import api


POI_TYPES = {
    "scenic": "景点",
    "TSTA": "潮汐站点",
}


def normalize_location(value: str) -> str:
    text = value.strip()
    if "," not in text:
        return text
    lon_str, lat_str = [part.strip() for part in text.split(",", 1)]
    lon, lat = float(lon_str), float(lat_str)
    if not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
        raise ValueError("经纬度超出有效范围")
    return f"{lon:.2f},{lat:.2f}"


def main():
    parser = argparse.ArgumentParser(description="搜索兴趣点(POI)")
    parser.add_argument("--location", required=True, help="POI名称、LocationID或“经度,纬度”")
    parser.add_argument("--poi-type", required=True, choices=["scenic", "TSTA"], help="POI类型")
    parser.add_argument("--city", help="限定搜索城市")
    parser.add_argument("--number", type=int, default=10, help="返回数量(1-20,默认10)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not isinstance(args.number, int) or not 1 <= args.number <= 20:
        print("错误: number 参数必须在 1-20 之间", file=sys.stderr)
        sys.exit(1)

    try:
        location = normalize_location(args.location)
    except ValueError as e:
        print(f"错误: 无法解析 location - {e}", file=sys.stderr)
        sys.exit(1)

    params = {
        "location": location,
        "type": args.poi_type,
        "number": args.number,
        "lang": args.lang,
    }
    if args.city:
        params["city"] = args.city.strip()

    result = api.request("geo/v2/poi/lookup", params)
    if not result:
        print("错误: 搜索POI失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    pois = result.get("poi", [])
    print(f"\n📍 {args.location} - {POI_TYPES[args.poi_type]}搜索")
    print("=" * 60)

    for poi in pois:
        print(
            f"📌 {poi.get('name', '')} ({poi.get('type', '')}) - "
            f"{poi.get('adm1', '')}{poi.get('adm2', '')} | ID: {poi.get('id', '')}"
        )


if __name__ == "__main__":
    main()