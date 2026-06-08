"""
Stage 4: Brevo — Send personalized outreach emails to each contact.
Each email is personalized with the contact's name, title, and company.
"""

import os
import requests
import time

BREVO_API_KEY = os.getenv("BREVO_API_KEY")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "rogue@nanoflare.xyz")
SENDER_NAME = os.getenv("SENDER_NAME", "Gokul from Nanoflare")
BREVO_SEND_URL = "https://api.brevo.com/v3/smtp/email"


def _build_email_html(contact: dict) -> tuple[str, str]:
    """
    Build a personalized subject + HTML body for the contact.
    """
    first_name = contact["name"].split()[0] if contact["name"] else "there"
    title = contact.get("title", "")
    domain = contact.get("domain", "your company")

    subject = f"Quick question for {first_name} at {domain}"

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; font-size: 15px; color: #222; max-width: 600px;">

    <p>Hi {first_name},</p>

    <p>I came across <strong>{domain}</strong> and was genuinely impressed by what your team is building.
    {"As " + title + ", I imagine" if title else "I imagine"} you're constantly looking for ways to scale
    outreach and generate pipeline without adding headcount.</p>

    <p>At <strong>Nanoflare</strong>, we help B2B teams automate their entire prospecting workflow —
    from finding lookalike companies to landing personalized emails in decision-makers' inboxes,
    all without a single manual step.</p>

    <p>I'd love to show you how we've helped similar companies cut prospecting time by 80%.
    Would you be open to a 15-minute call this week?</p>

    <p>You can grab a time here, or just reply to this email and we'll find something that works.</p>

    <p>Best,<br>
    <strong>{SENDER_NAME}</strong><br>
    <a href="https://nanoflare.xyz">nanoflare.xyz</a>
    </p>

    <p style="font-size: 11px; color: #999;">
    You're receiving this because your work was relevant to what we do.
    Reply "unsubscribe" to opt out.
    </p>

    </body>
    </html>
    """
    return subject, html


def send_email(contact: dict) -> bool:
    """
    Send a personalized outreach email to one contact via Brevo.
    Returns True on success, False on failure.
    """
    email_addr = contact.get("email", "")
    if not email_addr:
        print(f"    [!] Skipping {contact['name']} — no email address.")
        return False

    subject, html_content = _build_email_html(contact)

    payload = {
        "sender": {"name": SENDER_NAME, "email": SENDER_EMAIL},
        "to": [{"email": email_addr, "name": contact["name"]}],
        "subject": subject,
        "htmlContent": html_content,
    }

    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "api-key": BREVO_API_KEY,
    }

    try:
        response = requests.post(BREVO_SEND_URL, json=payload, headers=headers, timeout=20)
        response.raise_for_status()
        return True
    except requests.exceptions.HTTPError as e:
        print(f"    [!] Brevo HTTP error for {email_addr}: {e} — {response.text}")
        return False
    except Exception as e:
        print(f"    [!] Brevo request failed for {email_addr}: {e}")
        return False


def send_outreach_emails(contacts: list[dict]) -> dict:
    """
    Send personalized outreach to all contacts.
    Returns summary dict with sent/failed counts.
    """
    print(f"\n[Stage 4] Sending outreach emails via Brevo to {len(contacts)} contacts...")

    sent, failed, skipped = 0, 0, 0

    for contact in contacts:
        email = contact.get("email", "")
        name = contact.get("name", "Unknown")

        if not email:
            skipped += 1
            continue

        print(f"  → Sending to {name} <{email}>...")
        success = send_email(contact)

        if success:
            print(f"    [✓] Sent!")
            sent += 1
        else:
            failed += 1

        time.sleep(0.3)  # avoid hammering Brevo

    summary = {"sent": sent, "failed": failed, "skipped": skipped}
    print(f"\n  [✓] Email summary: {sent} sent, {failed} failed, {skipped} skipped (no email)")
    return summary
