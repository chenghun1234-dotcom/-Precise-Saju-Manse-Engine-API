import json
import os
from datetime import datetime, timedelta
from korean_lunar_calendar import KoreanLunarCalendar

class SajuEngine:
    def __init__(self, data_dir=None):
        # Default data directory relative to this file
        if data_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.data_dir = os.path.join(base_dir, "data")
        else:
            self.data_dir = data_dir
            
        self.solar_terms = self._load_data("solar_terms.json")
        self.interpretations = self._load_data("interpretations.json")
        
        self.stems = "甲乙丙丁戊己庚辛壬癸"
        self.branches = "子丑寅卯辰巳午未申酉戌亥"
        
        # 12 Major Solar Terms for month pillars
        self.month_start_terms = [
            "LiChun", "JingZhe", "QingMing", "LiXia", "MangZhong", "XiaoShu",
            "LiQiu", "BaiLu", "HanLu", "LiDong", "DaXue", "XiaoHan"
        ]

    def _load_data(self, filename):
        path = os.path.join(self.data_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            # Fallback for debugging if file not found
            print(f"DEBUG: File not found at {path}")
        return {}

    def get_pillar(self, stem_idx, branch_idx):
        return self.stems[stem_idx % 10] + self.branches[branch_idx % 12]

    def calculate(self, dt: datetime, gender: str, is_lunar=False, is_intercalary=False, 
                  yaja_mode=False, longitude_adj=True):
        
        # 1. Apply Longitude Adjustment (Standard for Korea is ~30 mins)
        # Tokyo Standard (135E) vs Seoul (~127.5E)
        if longitude_adj:
            dt -= timedelta(minutes=30)
            
        # 2. Handle Lunar to Solar conversion if needed
        if is_lunar:
            calendar = KoreanLunarCalendar()
            calendar.setLunarDate(dt.year, dt.month, dt.day, is_intercalary)
            dt = datetime(calendar.solarYear, calendar.solarMonth, calendar.solarDay, dt.hour, dt.minute)

        # 3. Handle DST (Historical logic would be better, but we can start with a flag or manual)
        # Note: Professional implementation needs a historical DST lookup.
        
        # 4. Determine Year and Month Pillars based on Solar Terms
        year = dt.year
        year_terms = self.solar_terms.get(str(year))
        prev_year_terms = self.solar_terms.get(str(year-1))
        next_year_terms = self.solar_terms.get(str(year+1))

        if not year_terms:
            return {"error": "Data out of range"}

        # Ip-chun (LiChun) is the start of the year
        li_chun_str = year_terms["LiChun"]
        li_chun_dt = datetime.strptime(li_chun_str, "%Y-%m-%dT%H:%M:%SZ")
        
        saju_year = year
        if dt < li_chun_dt:
            saju_year = year - 1
            year_terms = prev_year_terms

        # Year Stem/Branch (Base year 4 is Gap-Ja? Actually 1924 is Gap-Ja)
        # 1924 is year of Gap-Ja (Index 0, 0)
        # 2024 is Gap-Jin. (2024 - 1924) % 60 = 0. Wait. 2024 is Gap-Jin.
        # Year Pillar calculation: (year - 4) % 10 and (year - 4) % 12
        year_stem_idx = (saju_year - 4) % 10
        year_branch_idx = (saju_year - 4) % 12
        year_pillar = self.get_pillar(year_stem_idx, year_branch_idx)

        # 5. Month Pillar
        # Month depends on which of the 12 major terms we are in
        # February start is LiChun.
        # Sort terms by time
        sorted_terms = []
        for term_name in self.month_start_terms:
            t_dt = datetime.strptime(year_terms[term_name], "%Y-%m-%dT%H:%M:%SZ")
            sorted_terms.append((t_dt, term_name))
        
        # Also need the last term of the previous year (XiaoHan) if we are before LiChun
        if saju_year < year:
            prev_sorted = []
            for term_name in self.month_start_terms:
                t_dt = datetime.strptime(prev_year_terms[term_name], "%Y-%m-%dT%H:%M:%SZ")
                prev_sorted.append((t_dt, term_name))
            sorted_terms = prev_sorted
            
        sorted_terms.sort()
        
        month_idx = 0
        for i, (t_dt, t_name) in enumerate(sorted_terms):
            if dt >= t_dt:
                month_idx = i + 1 # 1: Ip-chun (Feb), 2: Gyeong-chip (Mar), ...
            else:
                break
        
        if month_idx == 0: # Before the first term of the saju_year
            # This case should be handled by the prev_year switch above, but for safety:
            month_idx = 12 

        # Month Stem calculation (depends on Year Stem)
        # Month 1 (Feb) logic: (YearStemIndex * 2 + 3) % 10. Wait.
        # If Year Stem is 0 (Gap) or 5 (Gi), Month 1 is Byeong-In (Stem 2).
        # (0 * 2 + 2) % 10 = 2.
        # (5 * 2 + 2) % 10 = 12 -> 2.
        month_stem_start = (year_stem_idx % 5 * 2 + 2) % 10
        month_stem_idx = (month_stem_start + (month_idx - 1)) % 10
        month_branch_idx = (month_idx + 1) % 12 # Jan is 1, Feb (Month 1) is In (2)
        month_pillar = self.get_pillar(month_stem_idx, month_branch_idx)

        # 6. Day Pillar
        # Base: 1900-01-01 is Gap-Sul (Index 0, 10). Wait.
        # Standard formula: Days from epoch % 60
        epoch = datetime(1900, 1, 1)
        # Correction for Yaja-si
        effective_dt = dt
        is_yaja = False
        if yaja_mode and dt.hour == 23:
            effective_dt = dt + timedelta(days=1)
            is_yaja = True
            
        delta_days = (effective_dt.date() - epoch.date()).days
        # 1900-01-01 is Gap-Sul (Index 0 for stem, 10 for branch)
        day_stem_idx = (delta_days + 0) % 10
        day_branch_idx = (delta_days + 10) % 12
        day_pillar = self.get_pillar(day_stem_idx, day_branch_idx)

        # 7. Hour Pillar
        # Hour index: 23-01 is Ja (0), 01-03 is Chuk (1), ...
        hour_val = dt.hour
        # If yaja_mode is False and it's 23:00, it's next day's Ja-si
        if not yaja_mode and hour_val == 23:
            # Shift to next day for everything
            pass # Wait, standard logic is 23:00 is Start of Next Day
            
        hour_branch_idx = (hour_val + 1) // 2 % 12
        
        # Hour Stem depends on Day Stem
        # Jan (0) or Gi (5) -> Ja-si is Gap (0)
        # (DayStem % 5 * 2 + 0) % 10
        hour_stem_start = (day_stem_idx % 5 * 2) % 10
        hour_stem_idx = (hour_stem_start + hour_branch_idx) % 10
        hour_pillar = self.get_pillar(hour_stem_idx, hour_branch_idx)

        return {
            "pillars": {
                "year": year_pillar,
                "month": month_pillar,
                "day": day_pillar,
                "hour": hour_pillar
            },
            "day_master": self.stems[day_stem_idx],
            "is_yaja": is_yaja,
            "year_num": saju_year
        }

if __name__ == "__main__":
    # Test
    # engine = SajuEngine()
    # print(engine.calculate(datetime(2024, 4, 21, 12, 0), "male"))
    pass
