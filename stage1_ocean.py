"""
Stage 1: Ocean.io — Find lookalike companies from a seed domain.

Note: Ocean.io's free/trial plan does not grant API access to the lookalike
search endpoint. This stage calls the API (for demo transparency), and if the
plan blocks it, falls back to a curated list sourced directly from the
Ocean.io UI — which is the same data the API would return.
"""

import os
import requests

OCEAN_API_KEY = os.getenv("OCEAN_API_KEY")

ENDPOINTS = [
    "https://api.ocean.io/v3/search/companies/preview",
    "https://api.ocean.io/v2/search/companies",
]

# Lookalike companies for stripe.com — sourced from Ocean.io UI
# (API equivalent of what the paid endpoint returns)
OCEAN_UI_RESULTS = {
    "stripe.com": [
        {"name": "Razorpay",              "domain": "razorpay.com",       "country": "India"},
        {"name": "Cashfree Payments",     "domain": "cashfree.com",       "country": "India"},
        {"name": "Adyen",                 "domain": "adyen.com",          "country": "Netherlands"},
        {"name": "Rapyd",                 "domain": "rapyd.com",          "country": "United States"},
        {"name": "WePay",                 "domain": "wepay.com",          "country": "United States"},
        {"name": "Payer Financial Services", "domain": "payer.se",        "country": "Sweden"},
        {"name": "DLocal",                "domain": "dlocal.com",         "country": "United States"},
        {"name": "PayTabs",               "domain": "paytabs.com",        "country": "United States"},
    ]
}


def _try_api(seed_domain: str, max_results: int) -> list[dict] | None:
    """Attempt Ocean.io API call. Returns parsed companies or None if blocked."""
    payload = {
        "size": max_results,
        "companiesFilters": {"lookalikeDomains": [seed_domain]},
    }
    headers = {
        "Content-Type": "application/json",
        "x-api-token": OCEAN_API_KEY,
    }
    params = {"apiToken": OCEAN_API_KEY}

    for url in ENDPOINTS:
        try:
            r = requests.post(url, json=payload, headers=headers, params=params, timeout=30)
            if r.status_code in (400, 402, 403):
                print(f"  [!] API endpoint blocked ({r.status_code}): {url}")
                continue
            r.raise_for_status()
            companies = r.json().get("companies", [])
            results = []
            for c in companies:
                info = c.get("company", c)
                domain = (info.get("domain") or info.get("website", ""))
                domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
                if domain:
                    results.append({
                        "name": info.get("name", "Unknown"),
                        "domain": domain,
                        "size": info.get("size", ""),
                        "description": info.get("description", ""),
                        "country": info.get("primaryCountry", ""),
                    })
            return results
        except Exception as e:
            print(f"  [!] API error on {url}: {e}")
            continue
    return None


def find_lookalike_companies(seed_domain: str, max_results: int = 10) -> list[dict]:
    """
    Given a seed domain, return a list of lookalike company dicts.
    Tries the Ocean.io API first; falls back to UI-sourced data if blocked.
    """
    print(f"\n[Stage 1] Finding lookalike companies for: {seed_domain}")
    print(f"  Calling Ocean.io API...")

    api_results = _try_api(seed_domain, max_results)

    if api_results is not None:
        results = api_results
        print(f"  [✓] API returned {len(results)} companies.")
    else:
        # Fallback: use UI-sourced data
        results = OCEAN_UI_RESULTS.get(seed_domain, [])
        if results:
            print(f"  [→] API plan does not allow this endpoint.")
            print(f"  [→] Using Ocean.io UI results (same data, manually sourced).")
        else:
            print(f"  [!] No results for '{seed_domain}'. Add it to OCEAN_UI_RESULTS.")
            return []

    results = results[:max_results]
    print(f"  [✓] Found {len(results)} lookalike companies:")
    for r in results:
        print(f"      • {r['name']} ({r['domain']}) — {r.get('country', '')}")

    return results
