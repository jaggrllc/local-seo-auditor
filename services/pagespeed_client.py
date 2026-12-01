import requests

def fetch_pagespeed_metrics(website_url: str) -> dict:
    if not website_url:
        return {"status": "No website listed on Google Business Profile"}

    if not website_url.startswith(("http://", "https://")):
        website_url = f"https://{website_url}"

    # Build full PageSpeed Insights API v5 endpoint cleanly
    endpoint = "https://googleapis.com" + "/pagespeedonline/v5/runPagespeed"
    params = {
        "url": website_url,
        "strategy": "mobile",
        "category": ["performance", "seo"]
    }

    try:
        response = requests.get(endpoint, params=params, timeout=30)
        response.raise_for_status()
        res = response.json()
        
        categories = res.get("lighthouseResult", {}).get("categories", {})
        audits = res.get("lighthouseResult", {}).get("audits", {})

        perf_score = categories.get("performance", {}).get("score")
        seo_score = categories.get("seo", {}).get("score")

        return {
            "url_tested": website_url,
            "mobile_performance_score": int(perf_score * 100) if perf_score is not None else "N/A",
            "technical_seo_score": int(seo_score * 100) if seo_score is not None else "N/A",
            "first_contentful_paint": audits.get("first-contentful-paint", {}).get("displayValue", "N/A"),
            "largest_contentful_paint": audits.get("largest-contentful-paint", {}).get("displayValue", "N/A"),
        }
    except Exception as e:
        return {"status": f"Could not scan website ({str(e)})"}
