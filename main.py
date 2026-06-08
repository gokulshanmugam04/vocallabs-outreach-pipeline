#!/usr/bin/env python3
"""
Automated Cold Outreach Pipeline
=================================
One input → Four stages → Outreach emails sent.

Usage:
    python main.py <seed_domain>

Example:
    python main.py stripe.com
"""

import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from stage1_ocean import find_lookalike_companies
from stage2_prospeo import find_all_contacts
from stage3_eazyreach import enrich_with_eazyreach
from stage4_brevo import send_outreach_emails


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║         Automated Cold Outreach Pipeline                 ║
║   Ocean.io → Prospeo → Eazyreach → Brevo                ║
╚══════════════════════════════════════════════════════════╝
""")


def print_contact_summary(contacts: list[dict]):
    """Print a formatted table of contacts before firing emails."""
    print("\n" + "="*60)
    print("  SAFETY CHECKPOINT — Review contacts before sending")
    print("="*60)
    print(f"  {'NAME':<22} {'TITLE':<25} {'EMAIL':<30}")
    print("  " + "-"*77)
    for c in contacts:
        name = c.get("name", "")[:21]
        title = c.get("title", "N/A")[:24]
        email = c.get("email", "N/A")[:29]
        print(f"  {name:<22} {title:<25} {email:<30}")
    print("="*60)


def confirm_send(contacts: list[dict]) -> bool:
    """Ask user to confirm before sending emails."""
    print_contact_summary(contacts)
    print(f"\n  Ready to send {len(contacts)} outreach email(s).")
    answer = input("  Type 'yes' to send, or anything else to abort: ").strip().lower()
    return answer == "yes"


def main():
    print_banner()

    # --- Get seed domain from CLI ---
    if len(sys.argv) < 2:
        print("Usage: python main.py <seed_domain>")
        print("Example: python main.py stripe.com")
        sys.exit(1)

    seed_domain = sys.argv[1].strip().lower()
    seed_domain = seed_domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")

    print(f"  Seed domain: {seed_domain}")
    print(f"  Sender: {os.getenv('SENDER_NAME')} <{os.getenv('SENDER_EMAIL')}>")

    # ── STAGE 1: Ocean.io ──────────────────────────────────────
    companies = find_lookalike_companies(seed_domain, max_results=10)
    if not companies:
        print("\n[!] No lookalike companies found. Exiting.")
        sys.exit(1)

    # ── STAGE 2: Prospeo ───────────────────────────────────────
    contacts = find_all_contacts(companies)
    if not contacts:
        print("\n[!] No contacts found. Exiting.")
        sys.exit(1)

    # ── STAGE 3: Eazyreach ─────────────────────────────────────
    contacts = enrich_with_eazyreach(contacts)

    # Filter out contacts with no email after enrichment
    contacts = [c for c in contacts if c.get("email")]
    if not contacts:
        print("\n[!] No contacts with valid emails. Exiting.")
        sys.exit(1)

    # ── SAFETY CHECKPOINT ──────────────────────────────────────
    if not confirm_send(contacts):
        print("\n  Aborted. No emails were sent.")
        sys.exit(0)

    # ── STAGE 4: Brevo ─────────────────────────────────────────
    summary = send_outreach_emails(contacts)

    # ── FINAL REPORT ───────────────────────────────────────────
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                   PIPELINE COMPLETE                      ║
╠══════════════════════════════════════════════════════════╣
║  Seed domain  : {seed_domain:<40}                        ║
║  Companies    : {len(companies):<40}                     ║
║  Contacts     : {len(contacts):<40}                      ║
║  Emails sent  : {summary['sent']:<40}                    ║
║  Failed       : {summary['failed']:<40}                  ║
║  Skipped      : {summary['skipped']:<40}                 ║
╚══════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
