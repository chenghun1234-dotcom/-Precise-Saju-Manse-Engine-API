class AnalysisEngine:
    def __init__(self, saju_engine):
        self.se = saju_engine
        self.elements_map = {
            "甲": "Wood", "乙": "Wood",
            "丙": "Fire", "丁": "Fire",
            "戊": "Earth", "己": "Earth",
            "庚": "Metal", "辛": "Metal",
            "壬": "Water", "癸": "Water",
            "寅": "Wood", "卯": "Wood",
            "巳": "Fire", "午": "Fire",
            "辰": "Earth", "戌": "Earth", "丑": "Earth", "未": "Earth",
            "申": "Metal", "酉": "Metal",
            "亥": "Water", "子": "Water"
        }
        self.yin_yang = {
            "甲": 1, "丙": 1, "戊": 1, "庚": 1, "壬": 1,
            "寅": 1, "辰": 1, "午": 1, "申": 1, "戌": 1,
            "乙": 0, "丁": 0, "己": 0, "辛": 0, "癸": 0,
            "卯": 0, "巳": 0, "未": 0, "酉": 0, "亥": 0, "丑": 0, "子": 0
        }
        
        # Relations: (Produce, Control)
        self.relations = {
            "Wood": ("Fire", "Earth"),
            "Fire": ("Earth", "Metal"),
            "Earth": ("Metal", "Water"),
            "Metal": ("Water", "Wood"),
            "Water": ("Wood", "Fire")
        }

    def get_ten_god(self, me_char, target_char):
        me_elem = self.elements_map[me_char]
        me_yy = self.yin_yang[me_char]
        target_elem = self.elements_map[target_char]
        target_yy = self.yin_yang[target_char]
        
        is_same_yy = (me_yy == target_yy)
        
        if me_elem == target_elem:
            return "Bi-gyeon" if is_same_yy else "Geob-jae"
        
        if self.relations[me_elem][0] == target_elem:
            return "Sik-sin" if is_same_yy else "Sang-gwan"
            
        if self.relations[me_elem][1] == target_elem:
            return "Pyeon-jae" if is_same_yy else "Jeong-jae"
            
        if self.relations[target_elem][1] == me_elem:
            return "Pyeon-gwan" if is_same_yy else "Jeong-gwan"
            
        if self.relations[target_elem][0] == me_elem:
            return "Pyeon-in" if is_same_yy else "Jeong-in"
            
        return "Unknown"

    def analyze(self, pillars):
        day_master = pillars["day"][0]
        
        # Element balance
        counts = {"Wood": 0, "Fire": 0, "Earth": 0, "Metal": 0, "Water": 0}
        ten_gods = {}
        
        positions = ["year_stem", "year_branch", "month_stem", "month_branch", 
                     "day_stem", "day_branch", "hour_stem", "hour_branch"]
        
        flat_chars = [
            pillars["year"][0], pillars["year"][1],
            pillars["month"][0], pillars["month"][1],
            pillars["day"][0], pillars["day"][1],
            pillars["hour"][0], pillars["hour"][1]
        ]
        
        for i, char in enumerate(flat_chars):
            counts[self.elements_map[char]] += 1
            if i != 4: # Skip day stem (self)
                ten_gods[positions[i]] = self.get_ten_god(day_master, char)
            else:
                ten_gods[positions[i]] = "Self"

        # Basic Shin-Sal (Yeok-ma, Do-hwa)
        # Simplified: Yeok-ma (寅申巳亥), Do-hwa (子午卯酉), Hwa-gae (辰戌丑未)
        notable_stars = []
        for char in flat_chars:
            if char in "寅申巳亥": notable_stars.append("Yeok-ma")
            if char in "子午卯酉": notable_stars.append("Do-hwa")
            if char in "辰戌丑未": notable_stars.append("Hwa-gae")
            
        return {
            "element_counts": counts,
            "ten_gods": ten_gods,
            "stars": list(set(notable_stars))
        }
