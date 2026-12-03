#!/usr/bin/env python3
"""
查询实时天气预警
"""

import argparse
import json
import sys

from qweather_api import api


def main():
    parser = argparse.ArgumentParser(description="查询实时天气预警")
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
        f"weatheralert/v1/current/{lat}/{lon}",
        {"lang": args.lang},
    )
    if not result:
        print("错误: 获取预警数据失败", file=sys.stderr)
        sys.exit(1)

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    alerts = result.get("alerts", [])
    if not alerts:
        print(f"\n✅ {args.city} 当前无生效预警")
        return

    print(f"\n⚠️  {args.city} 天气预警信息")
    print("=" * 60)

    for alert in alerts:
        event = alert.get("eventType", {})
        print(f"\n🚨 {alert.get('headline', '未知预警')}")
        print(f"📅 发布时间: {alert.get('issuedTime', '')}")
        print(f"🎯 事件类型: {event.get('name', '')} ({event.get('code', '')})")
        print(f"⚖️  严重程度: {alert.get('severity', '')}")
        print(f"⏳ 生效时间: {alert.get('effectiveTime', '')} ~ {alert.get('expireTime', '')}")
        print(f"📝 预警内容:\n{alert.get('description', '')}")


if __name__ == "__main__":
    main()