#!/usr/bin/env python3
"""cast_by_lunar_validate.py — 起卦前后必跑的元数据自检脚本(v2.1 新增)

📌 背景:
- 实战中发现的常见起卦错位根因:cast_by_lunar 的 hour 参数必传 24 小时制(0-23),不是时辰序(子=1)
- 函数内部走 hour_to_dizhi_idx(hour_24),传时辰序 6 → 算出错误的时辰地支

🎯 本脚本目标:
- 把"hour 必传 24 小时制"做成**硬规则 + 自动校验**
- 跑前(预期 metadata 校验)+ 跑后(实际 metadata 校验)
- 校验 year=农历年数字(不是地支序)+ 动爻/上下卦 自洽
- 违反任一硬规则 → exit 1,案例作废

📌 用法:
```bash
# 跑前:校验预期
python3 scripts/cast_by_lunar_validate.py pre \\
    --year 2026 --month 5 --day 8 --hour 9 \\
    --expected-year-branch 7  # 丙午年 → 午=7

# 跑后:校验实际
python3 scripts/cast_by_lunar_validate.py post \\
    --year 2026 --month 5 --day 8 --hour 9

# 自检脚本本身(sanity check)
python3 scripts/cast_by_lunar_validate.py self-test
```
"""
import sys
import argparse
from pathlib import Path

# 加载 plum_core
SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
from plum_core import cast_by_lunar, hour_to_dizhi_idx, year_dizhi_idx


# 12 时辰地支映射(1-12)
HOUR_TO_BRANCH = {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12}
HOUR_TO_BRANCH_NAME = {0: '子', 1: '丑', 2: '寅', 3: '卯', 4: '辰', 5: '巳', 6: '午', 7: '未', 8: '申', 9: '酉', 10: '戌', 11: '亥'}

# 常见农历年地支速查
YEAR_BRANCH_QUICK = {
    2024: 5,  # 甲辰年 → 辰=5
    2025: 6,  # 乙巳年 → 巳=6
    2026: 7,  # 丙午年 → 午=7
    2027: 8,  # 丁未年 → 未=8
    2028: 9,  # 戊申年 → 申=9
    2029: 10, # 己酉年 → 酉=10
}


def validate_pre(year, month, day, hour, expected_year_branch=None):
    """跑前校验:验证传入参数是否符合 plum_core 期望格式"""
    errors = []

    # 硬规则 1:hour 必传 0-23 (24 小时制)
    if not (0 <= hour <= 23):
        errors.append(f"❌ hour={hour} 超出 0-23 范围,必传 24 小时制数字(看起来像时辰序,如 6=午=7th branch 而非 hour=6)")

    # 硬规则 2:year 必传农历年数字(2026),不是地支序(7)
    if year < 100:  # 像是地支序(1-12)或时辰序(1-12)
        errors.append(f"❌ year={year} 像是地支序(应传农历年数字如 2026,不是 7=午)")

    # 硬规则 3:year_branch 与预期一致
    actual_year_branch = year_dizhi_idx(year)
    if expected_year_branch is not None:
        if actual_year_branch != expected_year_branch:
            errors.append(f"❌ year_branch 不符:实际={actual_year_branch},预期={expected_year_branch}")
    else:
        # 没传预期 → 用速查表对照
        if year in YEAR_BRANCH_QUICK:
            quick = YEAR_BRANCH_QUICK[year]
            if actual_year_branch != quick:
                errors.append(f"❌ year_branch 速查对照失败:year={year} 应得 {quick},实际得 {actual_year_branch}")

    # 硬规则 4:month 1-12
    if not (1 <= month <= 12):
        errors.append(f"❌ month={month} 超出 1-12 范围")

    # 硬规则 5:day 1-31
    if not (1 <= day <= 31):
        errors.append(f"❌ day={day} 超出 1-31 范围")

    return errors


def validate_post(year, month, day, hour):
    """跑后校验:执行 cast_by_lunar 并核对实际 metadata"""
    errors = []
    warnings = []

    # 执行
    upper, lower, line, meta = cast_by_lunar(year, month, day, hour, 0)

    # 核对 hour_branch
    expected_hour_branch = HOUR_TO_BRANCH[hour // 2] if hour not in (0, 23) else 1
    # hour_to_dizhi_idx 的真实行为:
    #   0 或 23 → 1 (子)
    #   其他 → ((hour+1)//2)+1
    expected_hour_branch_real = hour_to_dizhi_idx(hour)
    actual_hour_branch = meta.get('hour_branch_idx')

    if actual_hour_branch != expected_hour_branch_real:
        errors.append(f"❌ hour_branch 不符:hour={hour} 应得 {expected_hour_branch_real},实际得 {actual_hour_branch}")
    else:
        # 转时辰名
        hour_branch_name = {1: '子', 2: '丑', 3: '寅', 4: '卯', 5: '辰', 6: '巳', 7: '午', 8: '未', 9: '申', 10: '酉', 11: '戌', 12: '亥'}
        name = hour_branch_name.get(actual_hour_branch, '?')
        print(f"✅ hour={hour} → 时辰地支={actual_hour_branch}({name}时)")

    # 核对 year_branch
    expected_year_branch = year_dizhi_idx(year)
    actual_year_branch = meta.get('year_branch_idx')
    if actual_year_branch != expected_year_branch:
        errors.append(f"❌ year_branch 不符:year={year} 应得 {expected_year_branch},实际得 {actual_year_branch}")
    else:
        year_branch_name = {1: '子', 2: '丑', 3: '寅', 4: '卯', 5: '辰', 6: '巳', 7: '午', 8: '未', 9: '申', 10: '酉', 11: '戌', 12: '亥'}
        name = year_branch_name.get(actual_year_branch, '?')
        print(f"✅ year={year} → 年支={actual_year_branch}({name}年)")

    # 核对动爻自洽(0-6)
    if not (1 <= line <= 6):
        errors.append(f"❌ 动爻={line} 超出 1-6 范围(规则:余 0 取 6 爻动)")

    # 核对上下卦自洽(1-8 先天八卦数)
    if not (1 <= upper <= 8):
        errors.append(f"❌ 上卦={upper} 超出 1-8 先天八卦数")
    if not (1 <= lower <= 8):
        errors.append(f"❌ 下卦={lower} 超出 1-8 先天八卦数")

    # 输出卦象
    bagua = {1: '乾', 2: '兑', 3: '离', 4: '震', 5: '巽', 6: '坎', 7: '艮', 8: '坤'}
    print(f"✅ 上卦={upper}({bagua.get(upper, '?')}), 下卦={lower}({bagua.get(lower, '?')}), 动爻={line}")

    return errors, warnings


def self_test():
    """脚本本身的自检:跑 3 个已知 case 验证校验逻辑"""
    print("="*60)
    print("cast_by_lunar_validate.py self-test")
    print("="*60)

    # Case 1: 09:00 已知正确参数
    print("\n[Case 1] 09:00 — 已知正确")
    errs_pre = validate_pre(2026, 5, 8, 9, expected_year_branch=7)
    if errs_pre:
        print("❌ pre-validate failed:", errs_pre)
        return False
    errs_post, _ = validate_post(2026, 5, 8, 9)
    if errs_post:
        print("❌ post-validate failed:", errs_post)
        return False

    # Case 2: 06:00 已知正确参数
    print("\n[Case 2] 06:00 — 已知正确")
    errs_pre = validate_pre(2026, 5, 8, 6, expected_year_branch=7)
    if errs_pre:
        print("❌ pre-validate failed:", errs_pre)
        return False
    errs_post, _ = validate_post(2026, 5, 8, 6)
    if errs_post:
        print("❌ post-validate failed:", errs_post)
        return False

    # Case 3: 把 hour 传错(模拟错位事故)— pre-validate 不一定能自动识别
    print("\n[Case 3] hour=6 错传(模拟错位事故)")
    print("   ↑ hour=6 在 0-23 范围内是合法的 24h 数字,但本意应是 hour=9")
    print("   ↑ 这种错误本脚本无法自动识别(都是合法数字),需要在调用方拍板:")
    print("   ↑ ⚠️  调用 cast_by_lunar 前**先打印预期 hour**让用户/agent 确认")
    # 演示:即使不报错,运行后 meta 也会错
    errs_post, _ = validate_post(2026, 5, 8, 6)
    print(f"   ↑ 实际算出卦象 = 错误时辰的卦(把 09:00 当 06:00 算)")

    # Case 4:hour=24 越界 — 应该被 pre-validate 抓到
    print("\n[Case 4] hour=24 越界 — 必报错")
    errs_pre = validate_pre(2026, 5, 8, 24, expected_year_branch=7)
    if errs_pre:
        print("✅ pre-validate 抓到越界:")
        for e in errs_pre:
            print(f"   {e}")
    else:
        print("❌ pre-validate 没抓到 hour=24 越界,BUG")
        return False

    # Case 5:year=7 错传(把地支序当年份) — 应该被 pre-validate 抓到
    print("\n[Case 5] year=7 错传(把地支序当年份) — 必报错")
    errs_pre = validate_pre(7, 5, 8, 9, expected_year_branch=7)
    if errs_pre:
        print("✅ pre-validate 抓到地支序误传:")
        for e in errs_pre:
            print(f"   {e}")
    else:
        print("❌ pre-validate 没抓到 year=7,BUG")
        return False

    print("\n" + "="*60)
    print("✅ self-test 全部通过")
    print("="*60)
    return True


def main():
    parser = argparse.ArgumentParser(description="cast_by_lunar 元数据自检(v2.1)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pre = sub.add_parser("pre", help="跑前校验预期参数")
    p_pre.add_argument("--year", type=int, required=True)
    p_pre.add_argument("--month", type=int, required=True)
    p_pre.add_argument("--day", type=int, required=True)
    p_pre.add_argument("--hour", type=int, required=True)
    p_pre.add_argument("--expected-year-branch", type=int, default=None)

    p_post = sub.add_parser("post", help="跑后校验实际 metadata")
    p_post.add_argument("--year", type=int, required=True)
    p_post.add_argument("--month", type=int, required=True)
    p_post.add_argument("--day", type=int, required=True)
    p_post.add_argument("--hour", type=int, required=True)

    sub.add_parser("self-test", help="自检脚本")

    args = parser.parse_args()

    if args.cmd == "pre":
        errs = validate_pre(args.year, args.month, args.day, args.hour, args.expected_year_branch)
        if errs:
            print("\n".join(errs))
            sys.exit(1)
        else:
            print(f"✅ pre-validate passed: cast_by_lunar({args.year}, {args.month}, {args.day}, {args.hour})")
            print(f"   hour={args.hour} → {HOUR_TO_BRANCH_NAME[args.hour // 2]}时")
            sys.exit(0)

    elif args.cmd == "post":
        print(f"Running cast_by_lunar({args.year}, {args.month}, {args.day}, {args.hour}, 0)...")
        errs, warns = validate_post(args.year, args.month, args.day, args.hour)
        if errs:
            print("\n".join(errs))
            sys.exit(1)
        else:
            print("✅ post-validate passed")
            sys.exit(0)

    elif args.cmd == "self-test":
        ok = self_test()
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
