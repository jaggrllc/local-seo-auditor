import re
import textwrap
from datetime import datetime
from fpdf import FPDF

class AuditPDF(FPDF):
    def __init__(self, business_name: str):
        super().__init__()
        self.business_name = business_name

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, _sanitize_text(f"Local SEO & Google Business Profile Audit | {self.business_name}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.line(10, 18, 200, 18)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Generated on {datetime.now().strftime('%B %d, %Y')}  |  Page {self.page_no()}", align="C")

def _sanitize_text(text: str) -> str:
    replacements = {
        "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
        "\u2013": "-", "\u2014": "--", "\u2022": "-", "\u2026": "..."
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    clean = text.encode("latin-1", "ignore").decode("latin-1")
    # Wrap any unbroken words/URLs longer than 75 chars so fpdf2 never runs out of horizontal space
    words = [textwrap.fill(w, width=75, break_long_words=True) for w in clean.split(" ")]
    return " ".join(words)

def create_audit_pdf(business_name: str, city: str, report_md: str) -> bytes:
    pdf = AuditPDF(business_name)
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # Title Banner
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(pdf.epw, 10, _sanitize_text(f"Local SEO Growth Blueprint: {business_name}"), new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(pdf.epw, 7, _sanitize_text(f"Target Market: {city}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    for raw_line in report_md.splitlines():
        line = _sanitize_text(raw_line.strip())
        
        # Skip empty lines or raw Markdown table divider lines (e.g., |---|---|)
        if not line or re.match(r"^\|?[\s\-:|]+\|?$", line):
            pdf.ln(3)
            continue

        # Always reset X to left margin before rendering any line
        pdf.set_x(pdf.l_margin)

        if line.startswith("### "):
            pdf.ln(2)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(30, 64, 175)
            pdf.multi_cell(pdf.epw, 7, line.replace("### ", "").replace("**", ""), new_x="LMARGIN", new_y="NEXT")
        elif line.startswith("## ") or line.startswith("# "):
            pdf.ln(3)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 14)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(pdf.epw, 8, re.sub(r"^#+\s*", "", line).replace("**", ""), new_x="LMARGIN", new_y="NEXT")
        elif line.startswith(("- ", "* ")):
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(30, 41, 59)
            clean_bullet = "  - " + line[2:].replace("**", "")
            pdf.multi_cell(pdf.epw, 6, clean_bullet, new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(pdf.epw, 6, line.replace("**", ""), new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())
