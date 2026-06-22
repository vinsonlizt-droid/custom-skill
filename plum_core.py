#!/usr/bin/env python3
"""
梅花易數共用核心模組

由 cast.py / record_case.py / extract_to_yaml.py / validate_casebook.py 共用。
提供：
  - 卦象計算（已從 cast.py 抽出純計算函式）
  - fingerprint / 罕見旗標偵測
  - YAML stub 序列化（不依賴 PyYAML，手寫格式）
"""

import os
import sys
from datetime import datetime

# 八卦：數字 → (名, 符號, 自下而上二進位, 五行)
BAGUA = {
    1: ("乾", "☰", "111", "金"),
    2: ("兌", "☱", "110", "金"),
    3: ("離", "☲", "101", "火"),
    4: ("震", "☳", "100", "木"),
    5: ("巽", "☴", "011", "木"),
    6: ("坎", "☵", "010", "水"),
    7: ("艮", "☶", "001", "土"),
    8: ("坤", "☷", "000", "土"),
}
BIN2NUM = {v[2]: k for k, v in BAGUA.items()}

HEX_NAMES = {
    (1,1):"乾為天",(1,2):"天澤履",(1,3):"天火同人",(1,4):"天雷無妄",
    (1,5):"天風姤",(1,6):"天水訟",(1,7):"天山遯",(1,8):"天地否",
    (2,1):"澤天夬",(2,2):"兌為澤",(2,3):"澤火革",(2,4):"澤雷隨",
    (2,5):"澤風大過",(2,6):"澤水困",(2,7):"澤山咸",(2,8):"澤地萃",
    (3,1):"火天大有",(3,2):"火澤睽",(3,3):"離為火",(3,4):"火雷噬嗑",
    (3,5):"火風鼎",(3,6):"火水未濟",(3,7):"火山旅",(3,8):"火地晉",
    (4,1):"雷天大壯",(4,2):"雷澤歸妹",(4,3):"雷火豐",(4,4):"震為雷",
    (4,5):"雷風恆",(4,6):"雷水解",(4,7):"雷山小過",(4,8):"雷地豫",
    (5,1):"風天小畜",(5,2):"風澤中孚",(5,3):"風火家人",(5,4):"風雷益",
    (5,5):"巽為風",(5,6):"風水渙",(5,7):"風山漸",(5,8):"風地觀",
    (6,1):"水天需",(6,2):"水澤節",(6,3):"水火既濟",(6,4):"水雷屯",
    (6,5):"水風井",(6,6):"坎為水",(6,7):"水山蹇",(6,8):"水地比",
    (7,1):"山天大畜",(7,2):"山澤損",(7,3):"山火賁",(7,4):"山雷頤",
    (7,5):"山風蠱",(7,6):"山水蒙",(7,7):"艮為山",(7,8):"山地剝",
    (8,1):"地天泰",(8,2):"地澤臨",(8,3):"地火明夷",(8,4):"地雷復",
    (8,5):"地風升",(8,6):"地水師",(8,7):"地山謙",(8,8):"坤為地",
}

DIZHI = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]

# 8 自綜卦（綜卦 = 本卦）
SELF_REVERSE_GUA = {"乾為天", "坤為地", "坎為水", "離為火",
                     "山雷頤", "澤風大過", "風澤中孚", "雷山小過"}
# 8 錯綜同卦（錯卦 = 綜卦）
CUO_ZONG_IDENTICAL_GUA = {"天地否", "地天泰", "水火既濟", "火水未濟",
                          "澤雷隨", "山風蠱", "雷澤歸妹", "風山漸"}


def mod_or_divisor(n, divisor):
    r = n % divisor
    return r if r != 0 else divisor


def hexagram_6bit(upper, lower):
    return BAGUA[lower][2] + BAGUA[upper][2]


def parse_6bit(bits):
    lower = BIN2NUM[bits[0:3]]
    upper = BIN2NUM[bits[3:6]]
    return upper, lower


def derive_mutual(bits):
    lower = BIN2NUM[bits[1:4]]
    upper = BIN2NUM[bits[2:5]]
    return upper, lower


def derive_changed(bits, moving_yao):
    idx = moving_yao - 1
    new_bit = "1" if bits[idx] == "0" else "0"
    return bits[:idx] + new_bit + bits[idx+1:]


def derive_opposite(bits):
    return "".join("1" if b == "0" else "0" for b in bits)


def derive_reversed(bits):
    return bits[::-1]


def is_pure_qian_kun(upper, lower):
    return (upper, lower) in ((1, 1), (8, 8))


GEN = {"金":"水","水":"木","木":"火","火":"土","土":"金"}
KE  = {"金":"木","木":"土","土":"水","水":"火","火":"金"}


def relationship(ti, yong):
    """返回體用關係（enum 合法值）"""
    t = BAGUA[ti][3]; y = BAGUA[yong][3]
    if t == y: return "比和"
    if GEN.get(y) == t: return "用生體"
    if GEN.get(t) == y: return "體生用"
    if KE.get(y) == t: return "用剋體"
    if KE.get(t) == y: return "體剋用"
    return "未定"


def wangshuai(gua_num, lunar_month):
    """返回 (等級, 說明)，等級 ∈ {旺, 相, 休, 囚, 死}"""
    elem = BAGUA[gua_num][3]
    if lunar_month in (3, 6, 9, 12):
        ruling = "土"
    elif lunar_month in (1, 2):
        ruling = "木"
    elif lunar_month in (4, 5):
        ruling = "火"
    elif lunar_month in (7, 8):
        ruling = "金"
    elif lunar_month in (10, 11):
        ruling = "水"
    else:
        return "未評估", f"農曆月 {lunar_month} 無效"

    if elem == ruling: return "旺", f"{elem}當令"
    if GEN.get(ruling) == elem: return "相", f"{ruling}生{elem}"
    if GEN.get(elem) == ruling: return "休", f"{elem}生{ruling}，泄氣"
    if KE.get(elem) == ruling: return "囚", f"{elem}剋{ruling}，反受制"
    if KE.get(ruling) == elem: return "死", f"{ruling}剋{elem}"
    return "未評估", ""


def count_parties(ti_elem, mutual_upper, mutual_lower,
                  changed_upper, changed_lower, yong):
    """返回 (ti_party_list, yong_party_list)，各為 [(label, name)] 的 list"""
    def side(elem):
        if elem == ti_elem: return "體黨"
        if GEN.get(elem) == ti_elem: return "體黨"
        if KE.get(elem) == ti_elem: return "用黨"
        if KE.get(ti_elem) == elem: return "體黨"
        if GEN.get(ti_elem) == elem: return "用黨"
        return "中性"
    items = [
        ("用卦", BAGUA[yong][0], BAGUA[yong][3]),
        ("互上", BAGUA[mutual_upper][0], BAGUA[mutual_upper][3]),
        ("互下", BAGUA[mutual_lower][0], BAGUA[mutual_lower][3]),
        ("變上", BAGUA[changed_upper][0], BAGUA[changed_upper][3]),
        ("變下", BAGUA[changed_lower][0], BAGUA[changed_lower][3]),
    ]
    ti_party = []; yong_party = []
    for label, name, elem in items:
        s = side(elem)
        if s == "體黨": ti_party.append((label, name))
        elif s == "用黨": yong_party.append((label, name))
    return ti_party, yong_party


def compute_full(upper, lower, moving_yao, lunar_month=None):
    """核心計算：給定上下卦與動爻，算出所有卦象欄位。
    返回 dict，結構對齊 casebook/schema.yaml 的 gua / flags / fingerprint 欄位。
    """
    original_bits = hexagram_6bit(upper, lower)

    pure = is_pure_qian_kun(upper, lower)
    changed_bits = derive_changed(original_bits, moving_yao)
    changed_upper, changed_lower = parse_6bit(changed_bits)

    if pure:
        mutual_upper, mutual_lower = derive_mutual(changed_bits)
    else:
        mutual_upper, mutual_lower = derive_mutual(original_bits)

    # 體用：動爻所在卦為用
    if moving_yao <= 3:
        ti, yong = upper, lower
    else:
        ti, yong = lower, upper

    ti_yong = relationship(ti, yong)

    opposite_bits = derive_opposite(original_bits)
    opp_upper, opp_lower = parse_6bit(opposite_bits)
    reversed_bits = derive_reversed(original_bits)
    rev_upper, rev_lower = parse_6bit(reversed_bits)

    ben_name = HEX_NAMES[(upper, lower)]
    hu_name  = HEX_NAMES[(mutual_upper, mutual_lower)]
    bian_name = HEX_NAMES[(changed_upper, changed_lower)]
    cuo_name = HEX_NAMES[(opp_upper, opp_lower)]
    zong_name = HEX_NAMES[(rev_upper, rev_lower)]

    # 旺衰
    if lunar_month is not None:
        ti_ws, ti_ws_note = wangshuai(ti, lunar_month)
        yong_ws, _ = wangshuai(yong, lunar_month)
    else:
        ti_ws = yong_ws = "未評估"
        ti_ws_note = ""

    # 體黨 / 用黨
    ti_party, yong_party = count_parties(
        BAGUA[ti][3], mutual_upper, mutual_lower,
        changed_upper, changed_lower, yong
    )

    # 旗標
    flags = {
        "ben_is_self_reverse": ben_name in SELF_REVERSE_GUA,
        "cuo_zong_identical": ben_name in CUO_ZONG_IDENTICAL_GUA,
        "same_fingerprint_as": [],  # 由 record_case 時填
    }

    fingerprint = f"{ben_name}|{hu_name}|{bian_name}|{moving_yao}|{ti_yong}"

    return {
        "gua": {
            "ben": {
                "name": ben_name,
                "upper": BAGUA[upper][0],
                "lower": BAGUA[lower][0],
                "bits": original_bits,
            },
            "hu": {
                "name": hu_name,
                "upper": BAGUA[mutual_upper][0],
                "lower": BAGUA[mutual_lower][0],
                "note": "本卦純乾/純坤無互，此為變卦之互" if pure else "",
            },
            "bian": {
                "name": bian_name,
                "upper": BAGUA[changed_upper][0],
                "lower": BAGUA[changed_lower][0],
            },
            "cuo": {
                "name": cuo_name,
                "upper": BAGUA[opp_upper][0],
                "lower": BAGUA[opp_lower][0],
            },
            "zong": {
                "name": zong_name,
                "upper": BAGUA[rev_upper][0],
                "lower": BAGUA[rev_lower][0],
            },
            "moving_line": moving_yao,
            "ti": BAGUA[ti][0],
            "yong": BAGUA[yong][0],
            "ti_yong_rel": ti_yong,
            "wangshuai": {
                "ti": ti_ws,
                "yong": yong_ws,
                "note": ti_ws_note,
            },
            "faction": {
                "ti_party": [f"{l}{n}" for l, n in ti_party],
                "yong_party": [f"{l}{n}" for l, n in yong_party],
            },
        },
        "flags": flags,
        "fingerprint": fingerprint,
    }


# ──────────────────────────────────────────────
# YAML stub 序列化（手寫，不依賴 PyYAML）
# ──────────────────────────────────────────────

import re as _re
from datetime import date as _date, datetime as _datetime

# YAML 1.1 布林/null 保留字（不分大小寫）
_YAML_RESERVED = {"y","yes","n","no","true","false","on","off","null","~"}
# 數字樣式（整數、浮點、科學記號、inf/nan）
_YAML_NUM_RE = _re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$|^[+-]?\.(inf|nan)$", _re.IGNORECASE)

def _yaml_scalar(v):
    if v is None: return "null"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return str(v)
    # datetime → ISO-8601（PyYAML 會回傳 datetime；直接 str() 會得 "2026-04-22 10:30:00"，漂離輸入的 T 格式）
    if isinstance(v, _datetime): return v.isoformat()
    if isinstance(v, _date):     return v.isoformat()
    s = str(v)
    # 必須 quote 的情況
    needs_quote = (
        s == ""
        or any(c in s for c in [":", "#", "[", "]", "{", "}", "|", ">", "\n", "\t"])
        or s.startswith(" ") or s.endswith(" ")
        # YAML 保留字元起首（anchor/alias/tag/flow 指示/文件標記）
        or (s and s[0] in "*&!%@?,-`'\"")
        # 含 '*'、'&' 之類會被當 alias/anchor
        or "*" in s or "&" in s
        # 全數字字串（例 "010010" bits）會被 YAML 當 int/octal
        or (s and (s.isdigit() or (s.startswith("0") and len(s) > 1 and all(c in "01234567" for c in s))))
        # 布林/null 保留字（"yes"/"no"/"null"/"True" 等）
        or s.lower() in _YAML_RESERVED
        # 數字樣式（"1.0"、"1e5"、".inf"）
        or bool(_YAML_NUM_RE.match(s))
    )
    if needs_quote:
        escaped = s.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return s


def _dump_yaml(obj, indent=0):
    """極簡 YAML 序列化：dict / list / scalar。用於 stub 輸出。"""
    sp = "  " * indent
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                out.append(f"{sp}{k}:")
                out.append(_dump_yaml(v, indent + 1))
            elif isinstance(v, (dict, list)):
                out.append(f"{sp}{k}: {{}}" if isinstance(v, dict) else f"{sp}{k}: []")
            else:
                out.append(f"{sp}{k}: {_yaml_scalar(v)}")
    elif isinstance(obj, list):
        if not obj:
            return f"{sp}[]"
        for item in obj:
            if isinstance(item, dict):
                first = True
                for k, v in item.items():
                    prefix = f"{sp}- " if first else f"{sp}  "
                    first = False
                    if isinstance(v, (dict, list)) and v:
                        out.append(f"{prefix}{k}:")
                        out.append(_dump_yaml(v, indent + 2))
                    else:
                        out.append(f"{prefix}{k}: {_yaml_scalar(v)}")
            else:
                out.append(f"{sp}- {_yaml_scalar(item)}")
    else:
        out.append(f"{sp}{_yaml_scalar(obj)}")
    return "\n".join(out)


def emit_stub_yaml(computed, casting_meta, subject=None, question=None, case_id=None):
    """產出 YAML stub，含 cast.py 自動能填的所有欄位，其餘欄位用 TODO 佔位。

    computed: compute_full() 的返回
    casting_meta: dict with method, input, datetime_solar, datetime_lunar, notes
    subject: dict or None（不提供則用 TODO）
    question: dict or None
    case_id: int or None
    """
    stub = {
        "id": case_id if case_id is not None else "TODO",
        "schema_version": 1,
        "casting": casting_meta,
        "gua": computed["gua"],
        "flags": computed["flags"],
        "fingerprint": computed["fingerprint"],
        "subject": subject or {
            "canonical_id": "TODO",
            "display_name": "TODO",
            "relation": "TODO",
            "role_in_question": "primary",
        },
        "question": question or {
            "raw": "TODO",
            "normalized": "TODO",
            "type": {
                "primary": "TODO",
                "secondary": [],
                "source": "classical",
                "extension_reason": None,
            },
            "shape": "TODO",
        },
        "interpretation": {
            "confidence": "TODO",
            "confidence_reason": "TODO",
            "signals": [],
            "conclusion_summary": "TODO",
        },
        "timing": {
            "expected_window": {"start": None, "end": None, "basis": "TODO"},
            "followup_due": None,
        },
        "verification": {
            "status": "pending",
            "main_conclusion_hit": None,
            "sub_signals_hit": [],
            "verified_date": None,
            "source": None,
            "excluded_from_stats": False,
            "excluded_reason": None,
        },
        "related": [],
        "public_safe": False,
        "redact_fields": [],
    }
    return _dump_yaml(stub) + "\n"


# ──────────────────────────────────────────────
# 起卦方法分派（返回 upper, lower, moving, casting_meta）
# ──────────────────────────────────────────────

def year_dizhi_idx(lunar_year):
    return ((lunar_year - 4) % 12) + 1


def hour_to_dizhi_idx(hour_24):
    if hour_24 == 23 or hour_24 == 0:
        return 1
    return ((hour_24 + 1) // 2) + 1


def cast_by_lunar(year, month, day, hour, minute=0):
    y = year_dizhi_idx(year)
    h = hour_to_dizhi_idx(hour)
    sum_ymd = y + month + day
    sum_ymdh = sum_ymd + h
    upper = mod_or_divisor(sum_ymd, 8)
    lower = mod_or_divisor(sum_ymdh, 8)
    moving = mod_or_divisor(sum_ymdh, 6)
    return upper, lower, moving, {"year_branch_idx": y, "hour_branch_idx": h}


def cast_by_three_digits(n):
    if not (100 <= n <= 999):
        raise ValueError(f"三位數必須介於 100-999，收到 {n}")
    h = n // 100; t = (n // 10) % 10; u = n % 10
    if u == 0:
        # 與 cast.py CLI 一致：個位為 0 無法取動爻
        raise ValueError(f"個位數為 0，無法取動爻（收到 {n}）")
    upper = mod_or_divisor(h, 8)
    lower = mod_or_divisor(t if t > 0 else 8, 8)
    moving = mod_or_divisor(u, 6)
    return upper, lower, moving


def cast_by_report(numbers):
    if len(numbers) == 1:
        n = numbers[0]
        upper = mod_or_divisor(n if n > 0 else 8, 8)
        lower = upper
        moving = mod_or_divisor(n, 6)
    elif len(numbers) == 2:
        n1, n2 = numbers
        upper = mod_or_divisor(n1, 8)
        lower = mod_or_divisor(n2, 8)
        moving = mod_or_divisor(n1 + n2, 6)
    elif len(numbers) == 3:
        n1, n2, n3 = numbers
        upper = mod_or_divisor(n1, 8)
        lower = mod_or_divisor(n2 + n3, 8)
        moving = mod_or_divisor(n1 + n2 + n3, 6)
    else:
        raise ValueError("報數必須是 1、2、3 個數字")
    return upper, lower, moving


def cast_by_hour_minute(hour, minute):
    upper_raw = hour if hour > 0 else 8
    lower_raw = minute if minute > 0 else 8
    upper = mod_or_divisor(upper_raw, 8)
    lower = mod_or_divisor(lower_raw, 8)
    moving = mod_or_divisor(hour + minute, 6)
    return upper, lower, moving


def cast_by_external(upper_n, lower_n, moving_n):
    upper = mod_or_divisor(upper_n, 8)
    lower = mod_or_divisor(lower_n, 8)
    moving = mod_or_divisor(moving_n, 6)
    return upper, lower, moving
