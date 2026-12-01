import json
from openai import OpenAI

def generate_seo_audit(seo_data: dict, pagespeed_data: dict, target_keyword: str, city: str, openai_key: str) -> str:
    client = OpenAI(api_key=openai_key)

    system_prompt = (
        "You are a senior Local SEO strategist. Analyze the provided live Google Maps competitor data "
        "and mobile PageSpeed Insights metrics. Write an authoritative, actionable Local SEO audit "
        "and optimization package ready to deliver to a paying business owner."
    )

    user_prompt = f"""
    Target Keyword: {target_keyword} in {city}

    Live Google Maps Data:
    {json.dumps(seo_data, indent=2)}

    Live Website Mobile PageSpeed Data:
    {json.dumps(pagespeed_data, indent=2)}

    Deliver the following sections in clean Markdown:
    1. **Executive Competitor Gap Analysis**: Compare the client's rating, review count, and categories against the Top 3 local leaders.
    2. **Website Speed & Technical Local SEO Health**: Interpret their mobile PageSpeed & SEO scores and list 3 quick fixes.
    3. **Category & Attribute Recommendations**: Exact primary and secondary GBP categories to add based on top competitors.
    4. **SEO-Optimized Business Description**: Strictly under 750 characters, locally tailored to {city}.
    5. **10 Localized Service Descriptions**: High-converting service items targeting buyer-intent searches.
    6. **8 Customer Q&As**: Real questions local buyers ask + keyword-rich answers.
    7. **30-Day Google Posts Calendar**: 4 weekly posts with strong Calls-To-Action.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.4
    )
    return response.choices[0].message.content
