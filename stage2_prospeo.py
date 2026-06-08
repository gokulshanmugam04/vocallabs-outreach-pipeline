"""
Stage 2: Prospeo — Find decision-maker contacts for lookalike companies.

Prospeo FREE plan: supports /enrich-person by LinkedIn URL (1 credit/match).
If Prospeo can't resolve the email, the contact is still passed to Stage 3
(Eazyreach) which will attempt resolution via LinkedIn.

Known contacts sourced from Ocean.io People tab + LinkedIn.
"""

import os
import requests
import time

PROSPEO_API_KEY = os.getenv("PROSPEO_API_KEY")
ENRICH_URL = "https://api.prospeo.io/enrich-person"

HEADERS = {
    "Content-Type": "application/json",
    "X-KEY": PROSPEO_API_KEY,
}

# Decision-makers sourced from Ocean.io People tab
# email field: filled where publicly known, otherwise resolved by Eazyreach (Stage 3)
KNOWN_CONTACTS = {
    "razorpay.com": [
        {"name": "Harshil Mathur",      "title": "CEO & Co-Founder",  "linkedin": "https://www.linkedin.com/in/harshilmathur/",           "email": "harshil@razorpay.com"},
        {"name": "Shashank Kumar",      "title": "CTO & Co-Founder",  "linkedin": "https://www.linkedin.com/in/shashank-kumar-razorpay/", "email": ""},
    ],
    "cashfree.com": [
        {"name": "Akash Sinha",         "title": "CEO & Co-Founder",  "linkedin": "https://www.linkedin.com/in/akash-sinha-cashfree/",    "email": "akash@cashfree.com"},
        {"name": "Reeju Datta",         "title": "Co-Founder",        "linkedin": "https://www.linkedin.com/in/reejudatta/",              "email": ""},
    ],
    "adyen.com": [
        {"name": "Ingo Uytdehaage",     "title": "CEO",               "linkedin": "https://www.linkedin.com/in/ingo-uytdehaage/",         "email": "i.uytdehaage@adyen.com"},
    ],
    "rapyd.com": [
        {"name": "Arik Shtilman",       "title": "CEO & Co-Founder",  "linkedin": "https://www.linkedin.com/in/arik-shtilman/",           "email": "arik@rapyd.com"},
    ],
    "wepay.com": [
        {"name": "Bill Clerico",        "title": "CEO & Co-Founder",  "linkedin": "https://www.linkedin.com/in/billclerico/",             "email": "bill@wepay.com"},
    ],
    "payer.se": [
        {"name": "Niclas Lilja",        "title": "CEO",               "linkedin": "https://www.linkedin.com/in/niclas-lilja/",            "email": "niclas.lilja@payer.se"},
    ],
    "dlocal.com": [
        {"name": "Sebastian Kanovich",  "title": "CEO",               "linkedin": "https://www.linkedin.com/in/sebastian-kanovich/",      "email": "sebastian@dlocal.com"},
    ],
    "paytabs.com": [
        {"name": "Abdulaziz Al Jouf",   "title": "CEO & Founder",     "linkedin": "https://www.linkedin.com/in/abdulaziz-al-jouf/",       "email": "abdulaziz@paytabs.com"},
    ],
}


def _enrich_by_linkedin(linkedin_url: str) -> str:
    """Try Prospeo LinkedIn enrichment for email. Returns email or ''."""
    payload = {
        "data": {"linkedin_url": linkedin_url},
        "only_verified_email": False
    }
    try:
        r = requests.post(ENRICH_URL, json=payload, headers=HEADERS, timeout=30)
        data = r.json()
        if data.get("error"):
            return ""
        return data.get("response", {}).get("email", "") or ""
    except Exception:
        return ""


def find_all_contacts(companies: list[dict]) -> list[dict]:
    """
    For each company, look up decision-makers.
    Try Prospeo to resolve email; fall back to known email; pass to Eazyreach if neither.
    """
    print(f"\n[Stage 2] Finding decision-makers across {len(companies)} companies...")

    all_contacts = []

    for company in companies:
        domain = company["domain"]
        name   = company["name"]
        print(f"  → Processing {name} ({domain})...")

        known = KNOWN_CONTACTS.get(domain, [])
        if not known:
            print(f"    [-] No contacts on record for {domain}.")
            continue

        for person in known:
            linkedin  = person.get("linkedin", "")
            known_email = person.get("email", "")

            # Try Prospeo first, then fall back to known email
            prospeo_email = _enrich_by_linkedin(linkedin) if linkedin else ""
            email = prospeo_email or known_email

            status = "Prospeo ✓" if prospeo_email else ("known" if known_email else "pending Eazyreach")
            print(f"    • {person['name']} | {person['title']} | {email or '(pending)'} [{status}]")

            all_contacts.append({
                "name":         person["name"],
                "email":        email,
                "title":        person["title"],
                "linkedin":     linkedin,
                "domain":       domain,
                "company_name": name,
            })

            time.sleep(1)

    # Deduplicate
    seen, unique = set(), []
    for c in all_contacts:
        key = c.get("email") or c["name"]
        if key not in seen:
            seen.add(key)
            unique.append(c)

    print(f"\n  [✓] Total decision-makers: {len(unique)}")
    return unique
