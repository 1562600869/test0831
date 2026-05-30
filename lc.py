#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.leather_carving.json")

VALID_COMPLEXITIES = ["简单", "中等", "复杂", "极复杂"]
VALID_STEPS = ["设计", "打版", "裁皮", "雕刻", "染色", "封边", "组装"]


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"next_id": 1, "works": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_id(data):
    work_id = data["next_id"]
    data["next_id"] += 1
    return work_id


def cmd_add(args):
    data = load_data()
    work_id = get_next_id(data)

    if args.complexity not in VALID_COMPLEXITIES:
        print(f"错误：复杂度必须是以下之一：{'/'.join(VALID_COMPLEXITIES)}")
        sys.exit(1)

    work = {
        "id": work_id,
        "name": args.name,
        "style": args.style,
        "complexity": args.complexity,
        "start_date": args.start_date,
        "status": "进行中",
        "steps": [],
        "materials": [],
        "total_hours": 0,
        "material_cost": 0,
        "sale_price": None,
        "finish_date": None,
    }
    data["works"][str(work_id)] = work
    save_data(data)
    print(f"已添加作品：{work['name']} (ID: {work_id})")


def cmd_step(args):
    data = load_data()
    work_id = str(args.id)

    if work_id not in data["works"]:
        print(f"错误：找不到 ID 为 {args.id} 的作品")
        sys.exit(1)

    if args.action not in VALID_STEPS:
        print(f"错误：步骤必须是以下之一：{'/'.join(VALID_STEPS)}")
        sys.exit(1)

    work = data["works"][work_id]
    step = {
        "action": args.action,
        "date": args.date,
        "hours": args.hours,
    }
    work["steps"].append(step)
    work["total_hours"] += args.hours
    save_data(data)
    print(f"已记录步骤：{args.action} ({args.hours} 小时)")


def cmd_material(args):
    data = load_data()
    work_id = str(args.id)

    if work_id not in data["works"]:
        print(f"错误：找不到 ID 为 {args.id} 的作品")
        sys.exit(1)

    if args.cost < 0:
        print("错误：材料成本不能为负数")
        sys.exit(1)

    work = data["works"][work_id]
    cost_in_fen = int(round(args.cost * 100))
    material = {
        "name": args.name,
        "amount": args.amount,
        "unit": args.unit,
        "cost": cost_in_fen,
    }
    work["materials"].append(material)
    work["material_cost"] += cost_in_fen
    save_data(data)
    print(f"已记录材料：{args.name} ({args.amount} {args.unit}, 成本 {args.cost} 元)")


def cmd_finish(args):
    data = load_data()
    work_id = str(args.id)

    if work_id not in data["works"]:
        print(f"错误：找不到 ID 为 {args.id} 的作品")
        sys.exit(1)

    if args.sale_price <= 0:
        print("错误：售价必须大于 0 元")
        sys.exit(1)

    work = data["works"][work_id]
    work["status"] = "已完成"
    work["sale_price"] = int(round(args.sale_price * 100))
    work["finish_date"] = datetime.now().strftime("%Y-%m-%d")
    save_data(data)
    print(f"作品已完成：{work['name']}，售价 {args.sale_price} 元")


def cmd_profit(args):
    data = load_data()
    work_id = str(args.id)

    if work_id not in data["works"]:
        print(f"错误：找不到 ID 为 {args.id} 的作品")
        sys.exit(1)

    work = data["works"][work_id]

    if work["sale_price"] is None:
        print(f"错误：作品 {work['name']} 尚未完成，未设置售价")
        sys.exit(1)

    material_cost_yuan = work["material_cost"] / 100
    sale_price_yuan = work["sale_price"] / 100
    gross_profit = sale_price_yuan - material_cost_yuan

    print(f"作品：{work['name']}")
    print(f"售价：{sale_price_yuan:.2f} 元")
    print(f"材料成本：{material_cost_yuan:.2f} 元")
    print(f"总工时：{work['total_hours']} 小时")
    if gross_profit >= 0:
        print(f"毛利润（不含工时）：{gross_profit:.2f} 元")
    else:
        print(f"毛利润（不含工时）：亏本 {abs(gross_profit):.2f} 元")


def main():
    parser = argparse.ArgumentParser(description="手工皮雕作品追踪工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="添加新作品")
    add_parser.add_argument("name", help="作品名称")
    add_parser.add_argument("--style", required=True, help="风格")
    add_parser.add_argument("--complexity", required=True, help="复杂度")
    add_parser.add_argument("--start-date", required=True, help="开始日期 (YYYY-MM-DD)")

    step_parser = subparsers.add_parser("step", help="记录制作步骤")
    step_parser.add_argument("id", type=int, help="作品ID")
    step_parser.add_argument("--action", required=True, help="步骤名称")
    step_parser.add_argument("--date", required=True, help="日期 (YYYY-MM-DD)")
    step_parser.add_argument("--hours", type=float, required=True, help="花费小时数")

    material_parser = subparsers.add_parser("material", help="记录材料使用")
    material_parser.add_argument("id", type=int, help="作品ID")
    material_parser.add_argument("--name", required=True, help="材料名称")
    material_parser.add_argument("--amount", type=float, required=True, help="数量")
    material_parser.add_argument("--unit", required=True, help="单位")
    material_parser.add_argument("--cost", type=float, required=True, help="成本（元）")

    finish_parser = subparsers.add_parser("finish", help="完成作品")
    finish_parser.add_argument("id", type=int, help="作品ID")
    finish_parser.add_argument("--sale-price", type=float, required=True, help="售价（元）")

    profit_parser = subparsers.add_parser("profit", help="计算毛利润")
    profit_parser.add_argument("id", type=int, help="作品ID")

    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args)
    elif args.command == "step":
        cmd_step(args)
    elif args.command == "material":
        cmd_material(args)
    elif args.command == "finish":
        cmd_finish(args)
    elif args.command == "profit":
        cmd_profit(args)


if __name__ == "__main__":
    main()
