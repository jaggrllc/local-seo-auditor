import hmac
import streamlit as st
from services.serpapi_client import fetch_local_seo_data
from services.pagespeed_client import fetch_pagespeed_metrics
from services.openai_auditor import generate_seo_audit
from services.pdf_generator import create_audit_pdf

st.set_page_config(page_title="Local SEO & GBP Audit Engine", page_icon="📍", layout="wide")

# --- 1. PASSWORD PROTECTION GATE ---
def check_password() -> bool:
    if st.session_state.get("authenticated"):
        return True

    st.title("🔒 Private Local SEO Audit Engine")
    pwd = st.text_input("Enter App Password", type="password")
    if st.button("Unlock"):
        expected_pwd = st.secrets.get("APP_PASSWORD", "admin123")
        if hmac.compare_digest(pwd, expected_pwd):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    return False

if not check_password():
    st.stop()

# --- 2. SIDEBAR SETTINGS & BRANDING ---
st.sidebar.header("⚙️ Agency Branding & Keys")
default_brand = st.secrets.get("BRAND_NAME", "LocalRank Insights")
brand_name = st.sidebar.text_input("Agency / Fiverr Brand Name", value=default_brand)

openai_key = st.secrets.get("OPENAI_API_KEY") or st.sidebar.text_input("OpenAI API Key", type="password")
serpapi_key = st.secrets.get("SERPAPI_API_KEY") or st.sidebar.text_input("SerpApi Key", type="password")

# --- 3. MAIN APPLICATION ---
st.title("📍 Data-Backed Google Business Profile Auditor")

with st.form("audit_form"):
    col1, col2, col3 = st.columns(3)
    business_name = col1.text_input("Client Business Name", placeholder="e.g., Palmetto Plumbing Co.")
    city = col2.text_input("City & State", placeholder="e.g., North Charleston, SC")
    target_keyword = col3.text_input("Primary Service Keyword", placeholder="e.g., emergency plumber")
    submitted = st.form_submit_button("Run Live Competitor & Speed Audit")

if submitted:
    if not (openai_key and serpapi_key and business_name and city and target_keyword):
        st.error("Please fill in all fields and configure your API keys.")
    else:
        with st.spinner("1/3 Pulling live Google Maps competitor data..."):
            raw_maps_data = fetch_local_seo_data(business_name, city, target_keyword, serpapi_key)

        with st.spinner("2/3 Scanning client website mobile PageSpeed..."):
            client_website = raw_maps_data.get("client", {}).get("website")
            pagespeed_data = fetch_pagespeed_metrics(client_website)

        with st.expander("View Raw Google Maps & PageSpeed JSON Data"):
            st.json({"google_maps": raw_maps_data, "pagespeed": pagespeed_data})

        with st.spinner("3/3 Generating custom Local SEO strategy..."):
            report_md = generate_seo_audit(raw_maps_data, pagespeed_data, target_keyword, city, openai_key)
            pdf_bytes = create_audit_pdf(
                business_name=business_name,
                city=city,
                report_md=report_md,
                seo_data=raw_maps_data,
                pagespeed_data=pagespeed_data,
                brand_name=brand_name
            )

        st.success("Audit Complete!")

        dl_col1, dl_col2 = st.columns(2)
        dl_col1.download_button(
            label="📄 Download Branded Client Report (.pdf)",
            data=pdf_bytes,
            file_name=f"{business_name.replace(' ', '_')}_GBP_Audit.pdf",
            mime="application/pdf"
        )
        dl_col2.download_button(
            label="📝 Download Raw Markdown (.md)",
            data=report_md,
            file_name=f"{business_name.replace(' ', '_')}_GBP_Audit.md",
            mime="text/markdown"
        )

        st.markdown("---")
        st.markdown(report_md)
