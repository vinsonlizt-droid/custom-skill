#!/usr/bin/env python3
"""
梅花易数 · 数字起卦
用法:
  python3 cast_numbers.py <n1> <n2>          # 两数: n1=上卦, n2=下卦, 动爻=n1+n2÷6
  python3 cast_numbers.py <h> <t> <u>        # 三位数: 百/十/个 = 上/下/动
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from plum_core import compute_full, cast_by_report, cast_by_three_digits


def main():
    if len(sys.argv) < 3:
        print("用法:", file=sys.stderr)
        print("  两位数字: python3 cast_numbers.py <n1> <n2>", file=sys.stderr)
        print("  三位数字: python3 cast_numbers.py <h> <t> <u>", file=sys.stderr)
        sys.exit(1)

    nums = [int(x) for x in sys.argv[1:]]

    if len(nums) == 2:
        upper, lower, moving = cast_by_report(nums)
        method = f"两数起卦: n1={nums[0]}, n2={nums[1]}"
    elif len(nums) == 3:
        three = nums[0] * 100 + nums[1] * 10 + nums[2]
        if not (100 <= three <= 999):
            print(f"三位数字必须是 100-999,收到 {three}", file=sys.stderr)
            sys.exit(1)
        upper, lower, moving = cast_by_three_digits(three)
        method = f"三位数起卦: {nums[0]}/{nums[1]}/{nums[2]}"
    else:
        print("只支持 2 或 3 个数字", file=sys.stderr)
        sys.exit(1)

    result = compute_full(upper, lower, moving)
    g = result["gua"]

    print("=" * 50)
    print(f"🔮 梅花易数 · {method}")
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
    print(f"【卦气旺衰】 体={g['wangshuai']['ti']} (未传 --month,跳过旺衰)")
    print("=" * 50)
    print(f"指纹: {result['fingerprint']}")


if __name__ == "__main__":
    main()
