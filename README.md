# AI-Powered Smart City Intelligence System

Educational BQ-024 Week 05 project using Flask, NumPy, Chart.js and optional Groq AI.

## Features
- NumPy statistics, ranking, masking, broadcasting and linear trend estimates
- Traffic and AQI charts
- CSV upload validation and sample-data reset
- Live Groq mode or clearly labelled demo mode
- AI question answering and PDF report download

## Run on Windows PowerShell
```powershell
python --version
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```
Open http://127.0.0.1:5000

To enable live AI, edit `.env` and set `GROQ_API_KEY` and a currently supported `GROQ_MODEL`. Keep `.env` private and never commit it.
Without credentials, all NumPy, charts, reports and demo AI templates continue to work.

## CSV format
`location,traffic_d1,...,traffic_d7,aqi_d1,...,aqi_d7`
Use one row per location and numeric, non-negative readings.
