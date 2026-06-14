import os
from fpdf import FPDF
from datetime import datetime

from backend.config import REPORT_DIR


def safe_text(value):
    if value is None:
        return ""
    return str(value).encode("latin-1", "replace").decode("latin-1")


def generate_report(input_text, result):
    os.makedirs(REPORT_DIR, exist_ok=True)

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 10, "AgentShield AI Risk Report", ln=True, align="C")

    pdf.ln(10)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)

    pdf.ln(5)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Scan Summary", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Scan Type: {safe_text(result.get('scan_type'))}", ln=True)
    pdf.cell(0, 8, f"Risk Score: {safe_text(result.get('risk_score'))}/100", ln=True)
    pdf.cell(0, 8, f"Risk Level: {safe_text(result.get('risk_level'))}", ln=True)
    pdf.cell(0, 8, f"Detailed Label: {safe_text(result.get('detailed_label'))}", ln=True)
    pdf.cell(0, 8, f"Decision: {safe_text(result.get('action'))}", ln=True)
    pdf.cell(0, 8, f"Model Confidence: {safe_text(result.get('confidence'))}%", ln=True)
    pdf.cell(0, 8, f"Analysis Mode: {safe_text(result.get('mode'))}", ln=True)

    pdf.ln(5)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Threats Detected", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, safe_text(result.get("threats")))

    pdf.ln(5)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Model Explanation", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, safe_text(result.get("explanation")))

    pdf.ln(5)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Input Text", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, safe_text(input_text))

    pdf.ln(5)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Security Recommendation", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, safe_text(result.get("recommendations")))

    file_name = os.path.join(REPORT_DIR, "AgentShield_AI_Risk_Report.pdf")
    pdf.output(file_name)

    return file_name