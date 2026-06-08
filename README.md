# Automated Cold Outreach Pipeline

One input. Four stages. Zero humans in the loop.

## Architecture

```
company.domain → Ocean.io → Prospeo → Eazyreach → Brevo → 📧
                 lookalikes   contacts   enrich      send
```

## Setup

1. **Install dependencies**
   ```bash
   pip install requests python-dotenv
   ```

2. **Configure API keys** in `.env`:
   ```
   OCEAN_API_KEY=your_key
   PROSPEO_API_KEY=your_key
   EAZYREACH_API_KEY=your_key   # add once Vocallabs tops up credits
   BREVO_API_KEY=your_key
   SENDER_EMAIL=you@yourdomain.com
   SENDER_NAME=Your Name
   ```

3. **Verify your sender email in Brevo**
   - Go to Brevo → Settings → Senders & IP → Add a sender
   - Add `rogue@nanoflare.xyz` and verify it

## Run

```bash
python main.py stripe.com
```

## What happens

1. **Stage 1 — Ocean.io**: Finds 10 companies similar to `stripe.com` (same industry/size)
2. **Stage 2 — Prospeo**: Searches each domain for C-suite/VP emails
3. **Stage 3 — Eazyreach**: Enriches contacts via LinkedIn URL resolution (skipped if no credits)
4. **Safety checkpoint**: Shows you all contacts before any email fires
5. **Stage 4 — Brevo**: Sends personalized outreach to each contact

## File structure

```
main.py              # Orchestrator — run this
stage1_ocean.py      # Ocean.io lookalike search
stage2_prospeo.py    # Prospeo domain + LinkedIn email search
stage3_eazyreach.py  # Eazyreach LinkedIn → email resolver
stage4_brevo.py      # Brevo email sender with personalization
.env                 # API keys (never commit this)
```

## Edge cases handled

- Missing contacts for a domain → skip, continue to next
- Invalid/unverifiable emails → filtered out before sending
- No Eazyreach credits → stage 3 passes contacts through unchanged
- Rate limits → polite delays between API calls
- HTTP errors → caught per-stage, logged, pipeline continues
- Empty results at any stage → graceful exit with message
- Safety checkpoint → requires explicit "yes" before emails fire
