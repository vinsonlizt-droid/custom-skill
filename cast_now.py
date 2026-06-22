#!/usr/bin/env python3
"""
梅花易数 · 系统时间自动起卦 (通用 CLI)

默认：当下时间起卦(先天法,不加时)
用法: python3 cast_now.py [--month N] [--json]
  --month N   农历月(1-12),用于算卦气旺衰;不传则跳过旺衰
  --json      输出 JSON 而非人类可读格式
"""
import sys
import json
from datetime import datetime
from pathlib import Path

# 允许脚本独立运行(不依赖 cwd)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from plum_core import compute_full, cast_by_lunar, wangshuai
from lunar import solar_to_lunar


def main():
    args = sys.argv[1:]
    lunar_month_arg = None
    output_json = False
    for i, a in enumerate(args):
        if a == "--month" and i + 1 < len(args):
            lunar_month_arg = int(args[i + 1])
        elif a == "--json":
            output_json = True

    now = datetime.now()
    y, m, d, h, mi = now.year, now.month, now.day, now.hour, now.minute

    # 农历转换
    ly, lm, ld, _ = solar_to_lunar(y, m, d)
    if lunar_month_arg is None:
        lunar_month_arg = lm

    # 起卦
    upper, lower, moving, meta = cast_by_lunar(ly, lm, ld, h, mi)
    result = compute_full(upper, lower, moving, lunar_month=lunar_month_arg)

    if output_json:
        out = {
            "solar": f"{y:04d}-{m:02d}-{d:02d} {h:02d}:{mi:02d}",
            "lunar": f"{ly}年农历{lm}月{ld}日 {h:02d}:{mi:02d}",
            "lunar_month_used": lunar_month_arg,
            "meta": meta,
            **result,
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    # 人类可读格式
    g = result["gua"]
    print("=" * 50)
    print(f"🔮 梅花易数 · 系统时间起卦")
    print(f"   西元: {y:04d}-{m:02d}-{d:02d} {h:02d}:{mi:02d}")
    print(f"   农历: {ly}年{lm}月{ld}日 {h:02d}:{mi:02d}")
    print(f"   年支序: {meta['year_branch_idx']} | 时支序: {meta['hour_branch_idx']}")
    print("=" * 50)
    print(f"【本卦】 {g['ben']['name']}  (上{g['ben']['upper']} / 下{g['ben']['lower']})")
    print(f"【互卦】 {g['hu']['name']}  (上{g['hu']['upper']} / 下{g['hu']['lower']}){g['hu'].get('note', '')}")
    print(f"【变卦】 {g['bian']['name']}  (上{g['bian']['upper']} / 下{g['bian']['lower']})")
    print(f"【错卦】 {g['cuo']['name']}  (上{g['cuo']['upper']} / 下{g['cuo']['lower']})")
    print(f"【综卦】 {g['zong']['name']}  (上{g['zong']['upper']} / 下{g['zong']['lower']})")
    print("-" * 50)
    print(f"【动爻】 第 {g['moving_line']} 爻")
    print(f"【体卦】 {g['ti']}  /  【用卦】 {g['yong']}")
    print(f"【体用关系】 {g['ti_yong_rel']}")
    if g['wangshuai']['ti'] != '未評估':
        print(f"【卦气旺衰】 体={g['wangshuai']['ti']}({g['wangshuai']['note']}), 用={g['wangshuai']['yong']}")
    print(f"【体党】 {', '.join(g['faction']['ti_party']) or '(无)'}")
    print(f"【用党】 {', '.join(g['faction']['yong_party']) or '(无)'}")
    print("=" * 50)
    print(f"指纹: {result['fingerprint']}")
    if result['flags']['ben_is_self_reverse']:
        print("⚠️  旗标: 本卦自综(综卦 = 本卦)")
    if result['flags']['cuo_zong_identical']:
        print("⚠️  旗标: 错综同卦(错卦 = 综卦)")


if __name__ == "__main__":
    main()
