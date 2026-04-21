# Precise Saju-Manse Engine API

A high-performance, precision-focused Saju (Four Pillars of Destiny) engine designed for developers.

## Features
- **Accurate Astronomical Data**: Month and year pillars are calculated based on the Sun's ecliptic longitude (1900-2100).
- **Advanced Corrections**: Supports Yaja-si/Joja-si (Rat Hour logic), Longitude adjustment (30-min), and DST.
- **Multi-language**: Responses available in Korean (ko), Japanese (jp), and English (en).
- **Comprehensive Analysis**: Returns Ten Gods, Five Elements distribution, Daeun (Major Cycles), and Notable Stars.
- **Daily Fortune**: Modular fortune generation based on the user's Day Master and the current day's energy.
- **Serverless Ready**: Optimized for Vercel/AWS Lambda with zero-cost deployment.

## Endpoints
- `GET /v1/analyze`: Returns full Saju analysis.
- `GET /v1/fortune/today`: Returns daily luck summary.
- `GET /health`: Diagnostic monitoring.

## Getting Started
1. Install dependencies: `pip install -r requirements.txt`
2. Run locally: `uvicorn main:app --reload`
3. Deploy to Vercel: `vercel`

## RapidAPI Integration
Import the `openapi.yaml` into your RapidAPI provider dashboard to define endpoints and documentation automatically.
