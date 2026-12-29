from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def make_pdf(data, ai_text):
    buff = BytesIO()
    doc = SimpleDocTemplate(buff, pagesize=letter, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    story = [Paragraph("AI-Powered Smart City Intelligence Report", styles["Title"]),
             Paragraph("Educational report based on fictional sample or user-uploaded readings.", styles["Italic"]), Spacer(1, 14)]
    sections = [
        ("Executive Summary", f"Overall average traffic: {data['overall_traffic_mean']:.1f}. Overall average AQI: {data['overall_aqi_mean']:.1f}."),
        ("Traffic Analysis", f"Highest average traffic: {data['traffic_rank'][0]}. Average: {max(data['traffic_avg']):.1f}."),
        ("Air Quality Analysis", f"Highest average AQI: {data['aqi_rank'][0]}. Average: {max(data['aqi_avg']):.1f}."),
        ("Detected Anomalies", f"{len(data['traffic_flags'])} traffic flags and {len(data['aqi_flags'])} AQI flags. Flags indicate readings for review, not emergencies."),
        ("Trend Estimates", "Experimental next-day traffic estimates: " + "; ".join(f"{n}: {v:.1f}" for n,v in zip(data["locations"], data["predicted_traffic"]))),
        ("AI Recommendations / Explanation", ai_text.replace("\\n","<br/>")),
        ("Limitations and Data Quality", "Only seven days of readings are available. Linear trend estimates are educational, not reliable forecasts. Sample data are fictional.")
    ]
    for title, body in sections:
        story += [Paragraph(title, styles["Heading2"]), Paragraph(body, styles["BodyText"]), Spacer(1, 8)]
    table_data = [["Location","Avg traffic","Avg AQI","Traffic change"]]
    table_data += [[n, f"{t:.1f}", f"{a:.1f}", f"{p:.1f}%"] for n,t,a,p in zip(data["locations"],data["traffic_avg"],data["aqi_avg"],data["traffic_pct_change"])]
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#173d31")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),7)]))
    story += [Paragraph("Location Summary", styles["Heading2"]), table]
    doc.build(story)
    buff.seek(0)
    return buff
