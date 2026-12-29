from flask import Flask, render_template, jsonify, request, send_file
from analytics import analyze
from data_manager import sample_data, read_csv
from ai_helper import ask_ai, live_enabled
from report_generator import make_pdf

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1_000_000
current = {"locations": None, "traffic": None, "aqi": None, "source": "Fictional sample dataset"}

def get_data():
    if current["locations"] is None:
        return sample_data()
    return current["locations"], current["traffic"], current["aqi"]

def result():
    loc, tr, aq = get_data()
    return analyze(loc, tr, aq)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/dashboard")
@app.get("/api/analytics")
def dashboard():
    d = result()
    d["source"] = current["source"]
    d["ai_mode"] = "Live AI configured" if live_enabled() else "Demo Mode (no API key)"
    return jsonify(d)

@app.get("/api/traffic")
def traffic():
    d = result()
    return jsonify({"locations":d["locations"],"days":d["days"],"traffic":d["traffic"],"averages":d["traffic_avg"]})

@app.get("/api/air-quality")
def air_quality():
    d = result()
    return jsonify({"locations":d["locations"],"days":d["days"],"aqi":d["aqi"],"averages":d["aqi_avg"]})

@app.get("/api/predictions")
def predictions():
    d = result()
    return jsonify({"locations":d["locations"],"predicted_traffic":d["predicted_traffic"],"slopes":d["traffic_slopes"],"note":"Experimental educational estimates, not reliable forecasts."})

@app.post("/api/upload-dataset")
def upload():
    global current
    try:
        loc, tr, aq = read_csv(request.files.get("file"))
        # Validate before accepting.
        analyze(loc, tr, aq)
        current = {"locations":loc,"traffic":tr,"aqi":aq,"source":"Uploaded CSV"}
        return jsonify({"message":"CSV uploaded and analyzed successfully."})
    except Exception as e:
        return jsonify({"error":str(e)}), 400

@app.post("/api/reset")
def reset():
    global current
    current = {"locations":None,"traffic":None,"aqi":None,"source":"Fictional sample dataset"}
    return jsonify({"message":"Original sample dataset restored."})

@app.post("/api/ai/analyze")
@app.post("/api/ai/recommendations")
@app.post("/api/ai/explain")
def ai_analyze():
    d = result()
    return jsonify(ask_ai("Explain the findings and provide 3 to 5 practical non-emergency review suggestions in beginner-friendly language.", d))

@app.post("/api/ai/ask")
def ai_ask():
    q = (request.json or {}).get("question","").strip()
    if not q:
        return jsonify({"error":"Please enter a question."}), 400
    return jsonify(ask_ai(q, result()))

@app.post("/api/ai/generate-report")
def report():
    d = result()
    ai = ask_ai("Write a short weekly report with key findings and recommendations.", d)
    pdf = make_pdf(d, ai["text"])
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name="smart_city_weekly_report.pdf")

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error":"Upload is too large. Maximum size is 1 MB."}), 413

if __name__ == "__main__":
    print("\\nAI Smart City Intelligence is running at http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False)
