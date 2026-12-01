import requests

def fetch_local_seo_data(business_name: str, city: str, target_keyword: str, serpapi_key: str) -> dict:
    # Build full endpoint path cleanly
    base_url = "https://serpapi.com" + "/search.json"
    
    # 1. Fetch Client Profile
    client_params = {
        "engine": "google_maps",
        "q": f"{business_name} {city}",
        "api_key": serpapi_key
    }
    client_resp = requests.get(base_url, params=client_params, timeout=20)
    client_resp.raise_for_status()
    client_res = client_resp.json()
    
    if "error" in client_res:
        raise ValueError(f"SerpApi Error: {client_res['error']}")

    client_profile = client_res.get("place_results") or (client_res.get("local_results") or [{}])[0]

    # 2. Fetch Top 3 Local Competitors for Target Keyword
    comp_params = {
        "engine": "google_maps",
        "q": f"{target_keyword} {city}",
        "api_key": serpapi_key
    }
    comp_resp = requests.get(base_url, params=comp_params, timeout=20)
    comp_resp.raise_for_status()
    comp_res = comp_resp.json()
    competitors = (comp_res.get("local_results") or [])[:3]

    return {
        "client": {
            "title": client_profile.get("title"),
            "rating": client_profile.get("rating"),
            "reviews": client_profile.get("reviews"),
            "type": client_profile.get("type"),
            "address": client_profile.get("address"),
            "website": client_profile.get("website"),
            "description": client_profile.get("description"),
        },
        "top_competitors": [
            {
                "rank": idx + 1,
                "title": c.get("title"),
                "rating": c.get("rating"),
                "reviews": c.get("reviews"),
                "type": c.get("type"),
                "extensions": c.get("extensions", [])
            }
            for idx, c in enumerate(competitors)
        ]
    }
