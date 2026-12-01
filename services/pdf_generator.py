import re
import textwrap
from datetime import datetime
from fpdf import FPDF


class AuditPDF(FPDF):
    def __init__(self, business_name: str, brand_name: str = "LocalRank Insights"):
        super().__init__()
        self.business_name = business_name
        self.brand_name = brand_name

    def header(self):
        # Left side: Your Agency / Fiverr Brand Name
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 64, 175)
        self.cell(90, 8, _sanitize_text(self.brand_name.upper()), align="L")

        # Right side: Client Audit Title
        self.set_font("Helvetica", "", 9)
        self.set_text_color(100, 116, 139)
        self.cell(
            90,
            8,
            _sanitize_text(f"GBP & Local SEO Audit | {self.business_name}"),
            align="R",
            new_x="LMARGIN",
            new_y="NEXT",
        )
        self.set_draw_color(203, 213, 225)
        self.line(15, 18, 195, 18)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        footer_text = (
            f"Prepared exclusively by {self.brand_name}  |  "
            f"{datetime.now().strftime('%B %d, %Y')}  |  Page {self.page_no()}"
        )
        self.cell(0, 10, _sanitize_text(footer_text), align="C")


def _sanitize_text(text: str) -> str:
    if not text:
        return ""
    replacements = {
        "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
        "\u2013": "-", "\u2014": "--", "\u2022": "-", "\u2026": "..."
    }
    for k, v in replacements.items():
        text = str(text).replace(k, v)
    clean = text.encode("latin-1", "ignore").decode("latin-1")
    words = [textwrap.fill(w, width=70, break_long_words=True) for w in clean.split(" ")]
    return " ".join(words)


def _draw_competitor_table(pdf: FPDF, seo_data: dict, pagespeed_data: dict):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "Live Google Maps Competitor Benchmark", new_x="LMARGIN", new_y="NEXT")

    client = seo_data.get("client", {})
    competitors = seo_data.get("top_competitors", [])

    col_widths = [64, 24, 26, 42, 24]
    headers = ["Business Name", "Rating", "Reviews", "Primary Category", "Website"]

    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    for width, title in zip(col_widths, headers):
        pdf.cell(width, 8, title, border=1, align="C", fill=True)
    pdf.ln()

    rows = [
        {
            "label": f"[YOU] {client.get('title') or 'Client Business'}",
            "rating": f"{client.get('rating', 'N/A')} *" if client.get("rating") else "N/A",
            "reviews": str(client.get("reviews") or 0),
            "category": str(client.get("type") or "Missing"),
            "website": "Yes" if client.get("website") else "No",
            "is_client": True,
        }
    ]

    for comp in competitors:
        rows.append(
            {
                "label": f"#{comp.get('rank', '-')} {comp.get('title') or 'Competitor'}",
                "rating": f"{comp.get('rating', 'N/A')} *" if comp.get("rating") else "N/A",
                "reviews": str(comp.get("reviews") or 0),
                "category": str(comp.get("type") or "N/A"),
                "website": "Listed",
                "is_client": False,
            }
        )

    for row in rows:
        pdf.set_x(pdf.l_margin)
        if row["is_client"]:
            pdf.set_fill_color(239, 246, 255)
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(30, 58, 138)
        else:
            pdf.set_fill_color(248, 250, 252)
            pdf.set_font("Helvetica", "", 8.5)
            pdf.set_text_color(30, 41, 59)

        name_txt = _sanitize_text(row["label"])[:34]
        cat_txt = _sanitize_text(row["category"])[:22]

        pdf.cell(col_widths[0], 7.5, f" {name_txt}", border=1, align="L", fill=True)
        pdf.cell(col_widths[1], 7.5, row["rating"], border=1, align="C", fill=True)
        pdf.cell(col_widths[2], 7.5, row["reviews"], border=1, align="C", fill=True)
        pdf.cell(col_widths[3], 7.5, cat_txt, border=1, align="C", fill=True)
        pdf.cell(col_widths[4], 7.5, row["website"], border=1, align="C", fill=True)
        pdf.ln()

    perf = pagespeed_data.get("mobile_performance_score", "N/A")
    seo_sc = pagespeed_data.get("technical_seo_score", "N/A")
    lcp = pagespeed_data.get("largest_contentful_paint", "N/A")

    pdf.ln(2)
    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_text_color(51, 65, 85)
    pdf.set_font("Helvetica", "B", 8.5)
    summary_bar = f"  Website Health Snapshot:  Mobile Speed Score: {perf}/100   |   Technical SEO Score: {seo_sc}/100   |   Load Speed (LCP): {lcp}"
    pdf.cell(180, 7, _sanitize_text(summary_bar), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)


def create_audit_pdf(
    business_name: str,
    city: str,
    report_md: str,
    seo_data: dict | None = None,
    pagespeed_data: dict | None = None,
    brand_name: str = "LocalRank Insights",
) -> bytes:
    pdf = AuditPDF(business_name, brand_name=brand_name)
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
    pdf.ln(4)

    if seo_data:
        _draw_competitor_table(pdf, seo_data, pagespeed_data or {})

    for raw_line in report_md.splitlines():
        line = _sanitize_text(raw_line.strip())

        if not line or re.match(r"^\|?[\s\-:|]+\|?$", line):
            pdf.ln(3)
            continue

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
