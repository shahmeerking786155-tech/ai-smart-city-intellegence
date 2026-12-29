import os
from dotenv import load_dotenv
load_dotenv()

def live_enabled():
    return bool(os.getenv("GROQ_API_KEY", "").strip())

def ask_ai(prompt, context):
    if not live_enabled():
        return {"mode": "demo", "text": demo_answer(context, prompt)}
    try:
        from groq import Groq
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        model = os.getenv("GROQ_MODEL", "").strip()
        if not model:
            raise RuntimeError("GROQ_MODEL is not configured in .env.")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role":"system","content":"You are a careful educational smart-city data analyst. Use only supplied calculated facts. Never invent measurements. State when data is insufficient. Suggestions are informational, not official instructions."},
                {"role":"user","content":f"Computed data: {context}\nUser request: {prompt}"}
            ],
            temperature=0.3, max_tokens=900
        )
        return {"mode":"live", "text":response.choices[0].message.content}
    except Exception as exc:
        return {"mode":"demo", "text":demo_answer(context, prompt), "warning":"Live AI unavailable; showing labelled demo response."}

def demo_answer(d, prompt=""):
    top_t = d["traffic_rank"][0]
    top_a = d["aqi_rank"][0]
    rising = [name for name, slope in zip(d["locations"], d["traffic_slopes"]) if slope > 0]
    return (
        "DEMO MODE — this is a predefined template, not a live AI response.\n\n"
        f"Traffic: {top_t} has the highest average traffic ({d['traffic_avg'][d['locations'].index(top_t)]:.1f} vehicles/day). "
        f"Air quality: {top_a} has the highest average AQI ({d['aqi_avg'][d['locations'].index(top_a)]:.1f}). "
        f"Locations with an upward traffic trend: {', '.join(rising) if rising else 'none detected'}. "
        f"There are {d['high_aqi_count']} readings above the configured AQI threshold of {d['aqi_threshold']}.\n\n"
        "Suggested review actions: examine recurring congestion patterns; verify repeated high AQI readings with additional measurements; "
        "collect more days of data before making operational decisions. These are educational suggestions only."
    )
