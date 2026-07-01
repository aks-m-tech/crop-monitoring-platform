import io
import datetime
from fpdf import FPDF
import pandas as pd


class AgriOraclePDF(FPDF):
    def header(self):
        self.set_font("Arial", "B", 14)
        self.set_text_color(34, 139, 34)
        self.cell(0, 10, "AgriOracle AI - Crop Intelligence Report", 0, 1, "C")
        self.set_font("Arial", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1, "C")
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", 0, 0, "C")

    def section_title(self, title):
        self.set_font("Arial", "B", 12)
        self.set_text_color(34, 139, 34)
        self.cell(0, 10, title, 0, 1)
        self.ln(2)

    def add_text(self, label, value, color=None):
        self.set_font("Arial", "B", 10)
        if color:
            self.set_text_color(*color)
        else:
            self.set_text_color(50, 50, 50)
        self.cell(60, 7, f"{label}:", 0, 0)
        self.set_font("Arial", "", 10)
        self.set_text_color(30, 30, 30)
        self.cell(0, 7, str(value), 0, 1)
        self.set_text_color(50, 50, 50)

    def add_multi_text(self, label, value, color=None):
        self.set_font("Arial", "B", 10)
        if color:
            self.set_text_color(*color)
        else:
            self.set_text_color(50, 50, 50)
        self.cell(60, 7, f"{label}:", 0, 0)
        self.set_font("Arial", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 7, str(value))
        self.set_text_color(50, 50, 50)


def generate_pdf_report(diagnosis, stress, irrigation, yield_pred, water_savings, resilience, risk):
    pdf = AgriOraclePDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.section_title("1. Crop Diagnosis")
    pdf.add_text("Crop Type", diagnosis.get("crop_type", "N/A"))
    pdf.add_text("Growth Stage", diagnosis.get("growth_stage", "N/A"))
    pdf.add_text("Stress Level", diagnosis.get("stress_level", "N/A"), (220, 50, 50) if diagnosis.get("stress_level") in ["Severe", "Moderate"] else (50, 180, 50))
    pdf.add_text("Stress Index", f"{diagnosis.get('stress_score', 0)}/100")

    pdf.section_title("Reasons")
    for r in diagnosis.get("reasons", []):
        pdf.add_text("- ", r)

    pdf.section_title("Recommendations")
    for rec in diagnosis.get("recommendations", []):
        pdf.add_text("- ", rec)

    pdf.section_title("2. Moisture Stress Analysis")
    pdf.add_text("Stress Level", stress.get("stress_level", "N/A"))
    pdf.add_text("Confidence", f"{stress.get('confidence', 0)}%")
    pdf.add_text("Composite Score", f"{stress.get('composite_stress_score', 0)}/100")

    pdf.section_title("3. Irrigation Advisory")
    pdf.add_text("Recommended Water", f"{irrigation.get('recommended_water_mm', 0)} mm")
    pdf.add_text("Irrigation Window", irrigation.get("irrigation_window", "N/A"))
    pdf.add_text("Priority", irrigation.get("priority", "N/A"))

    pdf.section_title("4. Yield Forecast")
    pdf.add_text("Without Irrigation", f"{yield_pred.get('yield_without_irrigation_tons_per_ha', 0)} tons/ha")
    pdf.add_text("With Irrigation", f"{yield_pred.get('yield_with_irrigation_tons_per_ha', 0)} tons/ha")
    pdf.add_text("Improvement", f"{yield_pred.get('improvement_percentage', 0)}%")
    pdf.add_text("Yield Loss Risk", f"{yield_pred.get('yield_loss_risk_percentage', 0)}%")

    pdf.section_title("5. Water Saving Analysis")
    pdf.add_text("Traditional", f"{water_savings.get('traditional_irrigation_mm', 0)} mm")
    pdf.add_text("AI Recommended", f"{water_savings.get('ai_recommended_mm', 0)} mm")
    pdf.add_text("Water Saved", f"{water_savings.get('water_saved_percentage', 0)}%")
    pdf.add_text("Cost Saved", f"${water_savings.get('cost_saved_per_ha_usd', 0)}/ha")
    pdf.add_text("Energy Saved", f"{water_savings.get('energy_saved_kwh_per_ha', 0)} kWh/ha")

    pdf.section_title("6. Climate Resilience")
    pdf.add_text("Resilience Score", f"{resilience.get('resilience_score', 0)}/100")
    pdf.add_text("Risk Level", resilience.get("risk_level", "N/A"))

    pdf.section_title("7. Farm Risk Assessment")
    pdf.add_text("Risk Score", f"{risk.get('risk_score', 0)}/100")
    pdf.add_text("Risk Category", risk.get("risk_category", "N/A"))

    pdf_bytes = pdf.output(dest="S")
    if isinstance(pdf_bytes, str):
        pdf_bytes = pdf_bytes.encode("latin-1")
    return io.BytesIO(pdf_bytes)


def generate_csv_report(results_dict):
    df = pd.DataFrame(results_dict)
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer
