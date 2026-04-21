import ephem
import math
import json
from datetime import datetime, timedelta

def get_solar_terms(year):
    """
    Calculates the 24 solar terms for a given year using ephem.
    Solar terms occur when the Sun's ecliptic longitude is a multiple of 15 degrees.
    0: Spring Equinox (Chunfen)
    ...
    315: Ipchun (LiChun) - Start of Saju Year
    """
    terms_info = [
        (315, "LiChun"), (330, "YuShui"), (345, "JingZhe"), (0, "ChunFen"),
        (15, "QingMing"), (30, "GuYu"), (45, "LiXia"), (60, "XiaoMan"),
        (75, "MangZhong"), (90, "XiaZhi"), (105, "XiaoShu"), (120, "DaShu"),
        (135, "LiQiu"), (150, "ChuShu"), (165, "BaiLu"), (180, "QiuFen"),
        (195, "HanLu"), (210, "ShuangJiang"), (225, "LiDong"), (240, "XiaoXue"),
        (255, "DaXue"), (270, "DongZhi"), (285, "XiaoHan"), (300, "DaHan")
    ]
    
    results = {}
    
    sun = ephem.Sun()
    # Start searching from shortly before the year begins to catch terms near the start
    start_date = ephem.Date(f"{year-1}/12/20")
    
    for lon_deg, name in terms_info:
        # We need to find the moment when sun.ecliptic_lon == lon_deg
        # Ephem uses radians.
        target_lon = math.radians(lon_deg)
        
        # Use a simple Newton's method or binary search for high precision
        # For simplicity and reliability, we can use ephem's next_transit approach or iterative search
        
        def lon_diff(d):
            sun.compute(d)
            ecl = ephem.Ecliptic(sun)
            # Normalize to 0-2PI
            diff = (ecl.lon - target_lon + math.pi) % (2 * math.pi) - math.pi
            return diff

        current_d = start_date
        while True:
            sun.compute(current_d)
            ecl = ephem.Ecliptic(sun)
            if abs((ecl.lon - target_lon + math.pi) % (2 * math.pi) - math.pi) < math.radians(20):
                break
            current_d += 1 
            
        low = current_d - 2
        high = current_d + 2
        for _ in range(30): # More iterations for higher precision
            mid = low + (high - low) / 2
            if lon_diff(mid) < 0:
                low = mid
            else:
                high = mid
        
        final_date = ephem.Date(low)
        results[name] = final_date.datetime().strftime("%Y-%m-%dT%H:%M:%SZ")
        
    return results

def generate_all(start_year, end_year):
    all_data = {}
    for y in range(start_year, end_year + 1):
        print(f"Generating for {y}...")
        all_data[str(y)] = get_solar_terms(y)
    
    with open("data/solar_terms.json", "w") as f:
        json.dump(all_data, f, indent=2)

if __name__ == "__main__":
    generate_all(1900, 2101)
