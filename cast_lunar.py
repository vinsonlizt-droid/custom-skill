#!/usr/bin/env python3
"""
梅花易数 · 手传农历时间起卦
用法: python3 cast_lunar.py <農曆年> <農曆月> <農曆日> <HH> [MM]
  例: python3 cast_lunar.py 2026 6 19 15 30
"""
import sys
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from plum_core import compute_full, cast_by_lunar


def main():
    if len(sys.argv) < 5:
        print("用法: python3 cast_lunar.py <農曆年> <農曆月> <農曆日> <HH> [MM]", file=sys.stderr)
        sys.exit(1)

    ly = int(sys.argv[1])
    lm = int(sys.argv[2])
    ld = int(sys.argv[3])
    h = int(sys.argv[4])
    mi = int(sys.argv[5]) if len(sys.argv) > 5 else 0

    upper, lower, moving, meta = cast_by_lunar(ly, lm, ld, h, mi)
    result = compute_full(upper, lower, moving, lunar_month=lm)
    g = result["gua"]

    print("=" * 50)
    print(f"🔮 梅花易数 · 农历时间起卦")
    print(f"   农历: {ly}年{lm}月{ld}日 {h:02d}:{mi:02d}")
    print("=" * 50)
    print(f"【本卦】 {g['ben']['name']}  (上{g['ben']['upper']} / 下{g['ben']['lower']})")
    print(f"【互卦】 {g['hu']['name']}  (上{g['hu']['upper']} / 下{g['hu']['lower']})")
    print(f"【变卦】 {g['bian']['name']}  (上{g['bian']['upper']} / 下{g['bian']['lower']})")
    print(f"【错卦】 {g['cuo']['name']}  (上{g['cuo']['upper']} / 下{g['cuo']['lower']})")
    print(f"【综卦】 {g['zong']['name']}  (上{g['zong']['upper']} / 下{g['zong']['lower']})")
    print("-" * 50)
    print(f"【动爻】 第 {g['moving_line']} 爻")
    print(f"【体卦】 {g['ti']}  /  【用卦】 {g['yong']}")
    print(f"【体用关系】 {g['ti_yong_rel']}")
    print(f"【卦气旺衰】 体={g['wangshuai']['ti']}({g['wangshuai']['note']}), 用={g['wangshuai']['yong']}")
    print("=" * 50)
    print(f"指纹: {result['fingerprint']}")


if __name__ == "__main__":
    main()
