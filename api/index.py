import os
import sys
import traceback
from datetime import datetime
from typing import Optional, Annotated
from fastapi import FastAPI, Query, HTTPException, Header

# Add root directory to sys.path for Vercel discovery
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = FastAPI(title="Precise Saju-Manse Engine API")

# Initialize engines with error capturing
INIT_ERROR = None
try:
    from core.saju_engine import SajuEngine
    from core.daeun_engine import DaeunEngine
    from core.analysis_engine import AnalysisEngine
    from core.fortune_engine import FortuneEngine
    
    # New localized data path inside api/
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "data")
    
    se = SajuEngine(data_dir=data_path)
    de = DaeunEngine(se)
    ae = AnalysisEngine(se)
    fe = FortuneEngine(se)
except Exception:
    INIT_ERROR = traceback.format_exc()

@app.get("/")
def home():
    if INIT_ERROR:
        return {
            "status": "error",
            "message": "Initialization failed",
            "debug": INIT_ERROR
        }
    return {"message": "Welcome to Precise Saju-Manse Engine API (Vercel)", "v": "1.0.3"}

@app.get("/v1/analyze")
def analyze_saju(
    dob: str = Query(..., description="YYYYMMDDHHMM (e.g. 199001011430)"),
    gender: str = Query(..., regex="^(male|female)$"),
    is_lunar: bool = False,
    is_intercalary: bool = False,
    yaja_mode: bool = True,
    longitude_adj: bool = True,
    lang: str = "ko",
    x_rapidapi_proxy_secret: Annotated[Optional[str], Header()] = None
):
    if INIT_ERROR:
        raise HTTPException(status_code=500, detail="Engine not initialized")
        
    # RapidAPI Proxy Secret Security
    PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET")
    if PROXY_SECRET and x_rapidapi_proxy_secret != PROXY_SECRET:
         raise HTTPException(status_code=403, detail="Invalid or missing Proxy Secret")

    try:
        dt = datetime.strptime(dob, "%Y%m%d%H%M")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYYMMDDHHMM.")

    # 1. Main Pillar Calculation
    res = se.calculate(dt, gender, is_lunar, is_intercalary, yaja_mode, longitude_adj)
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])

    # 2. Daeun Calculation
    daeun = de.calculate(dt, gender, res["pillars"]["year"], res["pillars"]["month"])

    # 3. Analysis (Ten Gods, Elements, stars)
    analysis = ae.analyze(res["pillars"])

    # 4. Interpretations
    pillars_meta = {}
    for pos, pillar in res["pillars"].items():
        stem = pillar[0]
        branch = pillar[1]
        
        s_meta = se.interpretations["kanji"]["stems"].get(stem, {})
        b_meta = se.interpretations["kanji"]["branches"].get(branch, {})
        
        pillars_meta[pos] = {
            "kanji": pillar,
            "stem": {"char": stem, "name": s_meta.get(lang, stem), "element": s_meta.get("element", "")},
            "branch": {"char": branch, "name": b_meta.get(lang, branch), "element": b_meta.get("element", "")}
        }

    return {
        "status": "success",
        "data": {
            "pillars": pillars_meta,
            "day_master": res["day_master"],
            "daeun": daeun,
            "analysis": analysis
        }
    }

@app.get("/v1/fortune/today")
def get_fortune(
    day_master: str = Query(..., description="Stem of Day Master (e.g. 甲)"),
    lang: str = "ko",
    x_rapidapi_proxy_secret: Annotated[Optional[str], Header()] = None
):
    if INIT_ERROR:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    # RapidAPI Proxy Secret Security
    PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET")
    if PROXY_SECRET and x_rapidapi_proxy_secret != PROXY_SECRET:
         raise HTTPException(status_code=403, detail="Invalid or missing Proxy Secret")

    now = datetime.now()
    fortune = fe.get_daily_fortune(day_master, now, lang)
    return {"status": "success", "data": fortune}

@app.get("/health")
def health():
    return {"status": "ok", "init": "ok" if not INIT_ERROR else "failed"}
