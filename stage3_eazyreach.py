"""
Stage 3: Eazyreach — Resolve LinkedIn URLs to verified work emails.
Used as an enrichment pass on top of Prospeo contacts.
If Eazyreach API key is not set or credits are 0, this stage passes contacts through unchanged.
"""

import os
import requests
import time

EAZYREACH_API_KEY = os.getenv("EAZYREACH_API_KEY", "")
EAZYREACH_URL = "https://studio.eazyreach.app/api/v1/reveal"


def _resolve_linkedin_email(linkedin_url: str) -> str | None:
    """
    Call Eazyreach to resolve a LinkedIn URL to a verified email.
    Returns email string or None if not found / API unavailable.
    """
    if not EAZYREACH_API_KEY or EAZYREACH_API_KEY == "PASTE_YOUR_EAZYREACH_KEY_HERE":
        return None

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {EAZYREACH_API_KEY}",
    }

    payload = {"linkedin_url": linkedin_url}

    try:
        response = requests.post(
            EAZYREACH_URL,
            json=payload,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()
        data = response.json()
        return data.get("email") or data.get("work_email")
    except Exception:
        return None


def enrich_with_eazyreach(contacts: list[dict]) -> list[dict]:
    """
    For contacts that have a LinkedIn URL but no verified email,
    try to resolve via Eazyreach. Passes through all contacts regardless.
    """
    print(f"\n[Stage 3] Eazyreach email enrichment for {len(contacts)} contacts...")

    if not EAZYREACH_API_KEY or EAZYREACH_API_KEY == "PASTE_YOUR_EAZYREACH_KEY_HERE":
        print("  [!] Eazyreach API key not set — skipping enrichment, using Prospeo emails.")
        print("      (Add EAZYREACH_API_KEY to .env once credits are topped up)")
        return contacts

    enriched_count = 0

    for contact in contacts:
        linkedin = contact.get("linkedin", "")
        existing_email = contact.get("email", "")

        # Only try to enrich if we have a LinkedIn URL
        if not linkedin:
            continue

        resolved_email = _resolve_linkedin_email(linkedin)

        if resolved_email and resolved_email != existing_email:
            print(f"  [✓] Resolved email for {contact['name']}: {resolved_email}")
            contact["email"] = resolved_email
            contact["email_source"] = "eazyreach"
            enriched_count += 1
        
        time.sleep(0.3)  # gentle rate limiting

    print(f"  [✓] Eazyreach enriched {enriched_count} additional emails.")
    return contacts
