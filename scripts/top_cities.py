#!/usr/bin/env python3
"""
查询热门城市列表
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询热门城市列表")
    parser.add_argument("--number", type=int, default=10, help="返回数量(1-20,默认10)")
    parser.add_argument("--range", default="cn", help="ISO 3166 国家代码(默认cn,传空表示不限)")
    parser.add_argument("--lang", default="zh", help="语言(默认zh)")
    parser.add_argument("--raw", action="store_true", help="输出原始JSON")

    args = parser.parse_args()

    if not isinstance(args.number, int) or not 1 <= args.number <= 20:
        print("错误: number 参数必须在 1-20 之间", file=sys.stderr)
        sys.exit(1)

    range_value = args.range.strip().lower() if args.range else ""
    if range_value and (len(range_value) != 2 or not range_value.isalpha()):
        print("错误: range 应为 ISO 3166 两位国家代码,如 cn", file=sys.stderr)
        sys.exit(1)

    params = {"number": args.number, "lang": args.lang}
    if range_value:
        params["range"] = range_value

    result = api.request("geo/v2/city/top", params)
    if not result:
        print("错误: 获取热门城市数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    cities = result.get("topCityList", [])
    scope = range_value.upper() if range_value else "全球"
    print(f"\n🌆 热门城市列表 ({scope} TOP {args.number})")
    print("=" * 60)

    for city in cities:
        print(
            f"🏙️  {city.get('name', '')} ({city.get('adm1', '')} {city.get('country', '')}) - "
            f"ID: {city.get('id', '')}"
        )


if __name__ == "__main__":
    main()