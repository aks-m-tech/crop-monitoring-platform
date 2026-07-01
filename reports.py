import csv
import io
from datetime import datetime


def generate_csv_report(data: list, fieldnames: list) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)
    return buf.getvalue()


def generate_pdf_report(report_text: str) -> io.BytesIO:
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Courier", size=10)
        for line in report_text.split("\n"):
            pdf.cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
        buf = io.BytesIO()
        pdf_bytes = pdf.output(dest="S")
        if isinstance(pdf_bytes, bytes):
            buf.write(pdf_bytes)
        elif isinstance(pdf_bytes, str):
            buf.write(pdf_bytes.encode("utf-8"))
        else:
            buf.write(bytes(pdf_bytes))
        buf.seek(0)
        return buf
    except ImportError:
        pass
    try:
        from weasyprint import HTML
        html_content = f"<pre>{report_text}</pre>"
        buf = io.BytesIO()
        HTML(string=html_content).write_pdf(buf)
        buf.seek(0)
        return buf
    except ImportError:
        buf = io.BytesIO(report_text.encode("utf-8"))
        return buf


def generate_stress_report(
    crop: str,
    growth_stage: str,
    ndvi: float,
    moisture: float,
    stress_label: str,
    health_score_val: int,
    irrigation_advice_text: str,
    water_req: float,
    risk: str,
) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "=" * 50,
        "AI CROP STRESS DETECTION - ANALYSIS REPORT",
        "=" * 50,
        f"Generated: {now}",
        "",
        "--- INPUT PARAMETERS ---",
        f"Crop: {crop}",
        f"Growth Stage: {growth_stage}",
        f"NDVI: {ndvi:.2f}",
        f"Soil Moisture: {moisture:.0f}%",
        "",
        "--- RESULTS ---",
        f"Predicted Stress Level: {stress_label}",
        f"Health Score: {health_score_val}",
        "",
        "--- IRRIGATION ADVISORY ---",
        f"Recommendation: {irrigation_advice_text}",
        f"Water Requirement: {water_req} mm",
        f"Risk Level: {risk}",
        "",
        "--- DISCLAIMER ---",
        "This is an AI-generated advisory. Always consult with an agronomist.",
        "=" * 50,
    ]
    return "\n".join(lines)
