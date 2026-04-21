import json
import os
from datetime import datetime

class FortuneEngine:
    def __init__(self, saju_engine, data_dir="data"):
        self.se = saju_engine
        self.data_dir = data_dir
        self.templates = self._load_data("fortune_templates.json")

    def _load_data(self, filename):
        path = os.path.join(self.data_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def get_daily_fortune(self, day_master, target_dt, lang="ko"):
        # Calculate pillar for the target_dt (Today)
        # Use simplified calc or full engine
        today_pillar = self.se.calculate(target_dt, "male", longitude_adj=False) # Skip adj for generic day
        today_stem = today_pillar["pillars"]["day"][0]
        
        # Find Ten God relation between day_master and today_stem
        from core.analysis_engine import AnalysisEngine
        ae = AnalysisEngine(self.se)
        ten_god = ae.get_ten_god(day_master, today_stem)
        
        template = self.templates.get("general", {}).get(ten_god, {})
        lucky_elem = ae.elements_map[today_stem]
        lucky_info = self.templates.get("lucky_items", {}).get(lucky_elem, {})
        
        return {
            "summary": template.get(lang, "No data available."),
            "lucky": lucky_info.get(lang, ""),
            "today_pillar": today_pillar["pillars"]["day"]
        }
