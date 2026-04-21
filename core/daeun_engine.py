from datetime import datetime, timedelta

class DaeunEngine:
    def __init__(self, saju_engine):
        self.se = saju_engine
        self.stems = "甲乙丙丁戊己庚辛壬癸"
        self.branches = "子丑寅卯辰巳午未申酉戌亥"

    def calculate(self, dt: datetime, gender: str, year_pillar: str, month_pillar: str):
        # 1. Determine direction
        year_stem = year_pillar[0]
        # Yang stems: 甲, 丙, 戊, 庚, 壬 (Index 0, 2, 4, 6, 8)
        is_yang_year = self.stems.index(year_stem) % 2 == 0
        
        is_forward = (is_yang_year and gender == "male") or (not is_yang_year and gender == "female")
        
        # 2. Find closest solar term
        year = dt.year
        year_terms = self.se.solar_terms.get(str(year))
        prev_year_terms = self.se.solar_terms.get(str(year-1))
        next_year_terms = self.se.solar_terms.get(str(year+1))
        
        # We need all terms (24) to find the closest one
        all_terms_dt = []
        for y_data in [prev_year_terms, year_terms, next_year_terms]:
            if y_data:
                for t_name, t_str in y_data.items():
                    # Only the 12 major terms are used for Daeun start? 
                    # Traditionally, yes, the 12 major Jeol-gi.
                    if t_name in self.se.month_start_terms:
                        t_dt = datetime.strptime(t_str, "%Y-%m-%dT%H:%M:%SZ")
                        all_terms_dt.append(t_dt)
        
        all_terms_dt.sort()
        
        target_term = None
        if is_forward:
            # Next solar term
            for t in all_terms_dt:
                if t > dt:
                    target_term = t
                    break
        else:
            # Previous solar term
            for t in reversed(all_terms_dt):
                if t < dt:
                    target_term = t
                    break
        
        if not target_term:
            return None # Should not happen with 1900-2100 range

        # 3. Calculate Daeun-su (Start age)
        diff = abs((target_term - dt).total_seconds())
        # 3 days = 1 year => 3 * 24 * 3600 seconds = 1 year
        # 1 day = 4 months
        # 2 hours = 10 days
        
        total_days = diff / (24 * 3600)
        daeun_su = round(total_days / 3) 
        if daeun_su == 0: daeun_su = 1 # Traditional minimum is usually 1 or 0? 1 is safer.
        if daeun_su > 10: daeun_su = daeun_su % 10 # Should not happen? Maximum is 10.
        
        # 4. Generate 10 cycles
        month_stem_idx = self.stems.index(month_pillar[0])
        month_branch_idx = self.branches.index(month_pillar[1])
        
        cycles = []
        for i in range(1, 11):
            step = i if is_forward else -i
            s_idx = (month_stem_idx + step) % 10
            b_idx = (month_branch_idx + step) % 12
            
            cycles.append({
                "age": daeun_su + (i-1) * 10,
                "stem": self.stems[s_idx],
                "branch": self.branches[b_idx]
            })
            
        return {
            "direction": "forward" if is_forward else "backward",
            "start_age": daeun_su,
            "cycles": cycles
        }
