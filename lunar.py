"""
自給自足的國曆/農曆轉換模組。

資料來源：
- 年份資料表（yearInfos）為天文曆數（1900–2099），源自 lunar 專案
  （Fung F. Lee, Ricky Yeung 1988–2001）與 lunardate 0.2.2（LI Daobing 2008）。
- 本檔實作為 lunardate 的精簡移植，僅保留 Plum Blossom 起卦所需的
  solar↔lunar 轉換；移除 datetime 算術運算子與比較運算子。

授權注意：
- lunardate 為 GPLv2。本檔若對外發佈，整體專案需遵守 GPLv2 或進行
  clean-room 重新實作（資料表屬天文事實可沿用）。
"""

import datetime

__all__ = ["LunarDate", "solar_to_lunar", "lunar_to_solar"]

# 年份資料編碼說明：
#   bit 16:       閏月大小（1=30 日，0=29 日）
#   bit 15..4:    正月到臘月（bit 15=正月，bit 4=臘月），1=30 日、0=29 日
#   bit 3..0:     閏月月份（1–12，0=無閏月）
_YEAR_INFOS = [
    0x04bd8,
    0x04ae0, 0x0a570, 0x054d5, 0x0d260, 0x0d950,  # 1901–1905
    0x16554, 0x056a0, 0x09ad0, 0x055d2, 0x04ae0,  # 1906–1910
    0x0a5b6, 0x0a4d0, 0x0d250, 0x1d255, 0x0b540,  # 1911–1915
    0x0d6a0, 0x0ada2, 0x095b0, 0x14977, 0x04970,  # 1916–1920
    0x0a4b0, 0x0b4b5, 0x06a50, 0x06d40, 0x1ab54,  # 1921–1925
    0x02b60, 0x09570, 0x052f2, 0x04970, 0x06566,  # 1926–1930
    0x0d4a0, 0x0ea50, 0x06e95, 0x05ad0, 0x02b60,  # 1931–1935
    0x186e3, 0x092e0, 0x1c8d7, 0x0c950, 0x0d4a0,  # 1936–1940
    0x1d8a6, 0x0b550, 0x056a0, 0x1a5b4, 0x025d0,  # 1941–1945
    0x092d0, 0x0d2b2, 0x0a950, 0x0b557, 0x06ca0,  # 1946–1950
    0x0b550, 0x15355, 0x04da0, 0x0a5d0, 0x14573,  # 1951–1955
    0x052b0, 0x0a9a8, 0x0e950, 0x06aa0, 0x0aea6,  # 1956–1960
    0x0ab50, 0x04b60, 0x0aae4, 0x0a570, 0x05260,  # 1961–1965
    0x0f263, 0x0d950, 0x05b57, 0x056a0, 0x096d0,  # 1966–1970
    0x04dd5, 0x04ad0, 0x0a4d0, 0x0d4d4, 0x0d250,  # 1971–1975
    0x0d558, 0x0b540, 0x0b5a0, 0x195a6, 0x095b0,  # 1976–1980
    0x049b0, 0x0a974, 0x0a4b0, 0x0b27a, 0x06a50,  # 1981–1985
    0x06d40, 0x0af46, 0x0ab60, 0x09570, 0x04af5,  # 1986–1990
    0x04970, 0x064b0, 0x074a3, 0x0ea50, 0x06b58,  # 1991–1995
    0x05ac0, 0x0ab60, 0x096d5, 0x092e0, 0x0c960,  # 1996–2000
    0x0d954, 0x0d4a0, 0x0da50, 0x07552, 0x056a0,  # 2001–2005
    0x0abb7, 0x025d0, 0x092d0, 0x0cab5, 0x0a950,  # 2006–2010
    0x0b4a0, 0x0baa4, 0x0ad50, 0x055d9, 0x04ba0,  # 2011–2015
    0x0a5b0, 0x15176, 0x052b0, 0x0a930, 0x07954,  # 2016–2020
    0x06aa0, 0x0ad50, 0x05b52, 0x04b60, 0x0a6e6,  # 2021–2025
    0x0a4e0, 0x0d260, 0x0ea65, 0x0d530, 0x05aa0,  # 2026–2030
    0x076a3, 0x096d0, 0x04afb, 0x04ad0, 0x0a4d0,  # 2031–2035
    0x1d0b6, 0x0d250, 0x0d520, 0x0dd45, 0x0b5a0,  # 2036–2040
    0x056d0, 0x055b2, 0x049b0, 0x0a577, 0x0a4b0,  # 2041–2045
    0x0aa50, 0x1b255, 0x06d20, 0x0ada0, 0x14b63,  # 2046–2050
    0x09370, 0x049f8, 0x04970, 0x064b0, 0x168a6,  # 2051–2055
    0x0ea50, 0x06aa0, 0x1a6c4, 0x0aae0, 0x092e0,  # 2056–2060
    0x0d2e3, 0x0c960, 0x0d557, 0x0d4a0, 0x0da50,  # 2061–2065
    0x05d55, 0x056a0, 0x0a6d0, 0x055d4, 0x052d0,  # 2066–2070
    0x0a9b8, 0x0a950, 0x0b4a0, 0x0b6a6, 0x0ad50,  # 2071–2075
    0x055a0, 0x0aba4, 0x0a5b0, 0x052b0, 0x0b273,  # 2076–2080
    0x06930, 0x07337, 0x06aa0, 0x0ad50, 0x14b55,  # 2081–2085
    0x04b60, 0x0a570, 0x054e4, 0x0d160, 0x0e968,  # 2086–2090
    0x0d520, 0x0daa0, 0x16aa6, 0x056d0, 0x04ae0,  # 2091–2095
    0x0a9d4, 0x0a2d0, 0x0d150, 0x0f252,           # 2096–2099
]

_START_SOLAR_DATE = datetime.date(1900, 1, 31)  # 農曆 1900 年正月初一
_START_YEAR = 1900
_END_YEAR = _START_YEAR + len(_YEAR_INFOS)  # exclusive


def _enum_months(year_info):
    """依序產生該農曆年的所有月份 (月份, 該月天數, 是否閏月)。"""
    months = [(m, False) for m in range(1, 13)]
    leap = year_info % 16
    if 0 < leap <= 12:
        months.insert(leap, (leap, True))
    elif leap != 0:
        raise ValueError(f"year_info {year_info!r} 閏月欄位異常")

    for month, is_leap in months:
        if is_leap:
            days = 30 if (year_info >> 16) & 1 else 29
        else:
            days = 30 if (year_info >> (16 - month)) & 1 else 29
        yield month, days, is_leap


def _year_days(year_info):
    """該農曆年的總天數。"""
    return sum(days for _, days, _ in _enum_months(year_info))


_YEAR_DAYS = [_year_days(yi) for yi in _YEAR_INFOS]


class LunarDate:
    """農曆日期（僅保留 Plum Blossom 所需功能：轉換與屬性存取）。"""

    def __init__(self, year, month, day, is_leap_month=False):
        self.year = year
        self.month = month
        self.day = day
        self.isLeapMonth = bool(is_leap_month)

    def __repr__(self):
        return f"LunarDate({self.year}, {self.month}, {self.day}, {int(self.isLeapMonth)})"

    @staticmethod
    def fromSolarDate(year, month, day):
        solar = datetime.date(year, month, day)
        offset = (solar - _START_SOLAR_DATE).days
        if offset < 0:
            raise ValueError(f"{solar} 早於支援範圍（1900-01-31）")

        idx = 0
        for idx, year_day in enumerate(_YEAR_DAYS):
            if offset < year_day:
                break
            offset -= year_day
        else:
            raise ValueError(f"{solar} 晚於支援範圍（>= {_END_YEAR} 年）")

        lunar_year = _START_YEAR + idx
        for m, days, is_leap in _enum_months(_YEAR_INFOS[idx]):
            if offset < days:
                return LunarDate(lunar_year, m, offset + 1, is_leap)
            offset -= days
        raise ValueError("internal error: could not locate month")

    def toSolarDate(self):
        if not (_START_YEAR <= self.year < _END_YEAR):
            raise ValueError(f"年份超出範圍 [{_START_YEAR}, {_END_YEAR})")
        idx = self.year - _START_YEAR
        offset = sum(_YEAR_DAYS[:idx])

        target = (self.month, int(self.isLeapMonth))
        for m, days, is_leap in _enum_months(_YEAR_INFOS[idx]):
            if (m, int(is_leap)) == target:
                if not (1 <= self.day <= days):
                    raise ValueError("day out of range")
                offset += self.day - 1
                return _START_SOLAR_DATE + datetime.timedelta(days=offset)
            offset += days
        raise ValueError("month out of range")

    @classmethod
    def today(cls):
        t = datetime.date.today()
        return cls.fromSolarDate(t.year, t.month, t.day)

    @staticmethod
    def leapMonthForYear(year):
        if not (_START_YEAR <= year < _END_YEAR):
            raise ValueError(f"年份超出範圍 [{_START_YEAR}, {_END_YEAR})")
        leap = _YEAR_INFOS[year - _START_YEAR] % 16
        return leap if 0 < leap <= 12 else None


def solar_to_lunar(year, month, day):
    """函式式 API：國曆 → 農曆，回傳 (lunar_year, lunar_month, lunar_day, is_leap_month)。"""
    ld = LunarDate.fromSolarDate(year, month, day)
    return (ld.year, ld.month, ld.day, ld.isLeapMonth)


def lunar_to_solar(year, month, day, is_leap_month=False):
    """函式式 API：農曆 → 國曆，回傳 datetime.date。"""
    return LunarDate(year, month, day, is_leap_month).toSolarDate()


if __name__ == "__main__":
    # 自我檢查：幾個已知點
    checks = [
        ((1900, 1, 31), (1900, 1, 1, False)),
        ((1976, 10, 1), (1976, 8, 8, True)),
        ((2008, 10, 2), (2008, 9, 4, False)),
        ((2026, 4, 20), (2026, 3, 4, False)),
    ]
    for solar, expected in checks:
        got = solar_to_lunar(*solar)
        assert got == expected, f"{solar} -> {got}, 預期 {expected}"
        back = lunar_to_solar(*expected)
        assert (back.year, back.month, back.day) == solar, f"反向失敗：{expected} -> {back}"
    print("lunar.py self-check OK")
