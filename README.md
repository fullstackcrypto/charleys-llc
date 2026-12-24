# Ready-Set Solutions — mechanical services redesign

Proposed website for **CHARLEY’S LLC DBA Ready-Set Solutions**. Review branch only; main is unchanged.

## Features
- Mobile-first minimalist teal/charcoal design with existing Ready-Set identity.
- Manual gate hardware, door hardware, compact mechanical assembly, and accessible plug-in water-feature component offerings.
- Indicative labor-only pricing. These are business targets, not proven market averages or guaranteed quotes.
- Server-validated inquiry form with CSRF token, honeypot, delivery confirmation, and explicit owner approval.
- Preserves /, /services, /pricing, /booking, /contact, /thanks aliases.
- No fake calendar integration or false promise that payments are enabled.

## IMPORTANT — configure before merging
Heroku config vars:
- **SECRET_KEY**: long unpredictable secret.
- **FLASK_ENV=production** for secure session cookies.
- Inquiry delivery (choose ONE):
  - **INQUIRY_WEBHOOK_URL**: an HTTPS service you control accepting URL-encoded POST requests; test securely, avoid public unprotected webhooks, OR
  - **SMTP_HOST**, **SMTP_PORT** (default 587), **SMTP_USERNAME**, **SMTP_PASSWORD**, **INQUIRY_FROM_EMAIL** (actual key is SMTP_FROM_EMAIL), **INQUIRY_TO_EMAIL**.
- Optionally **SERVICE_AREA_LABEL**: only update after confirming the actual service area.

Before launch: verify domain, Heroku deployment, service scope, pricing, and a real inquiry end to end. **No automated booking or Stripe payments are active**. A future payment link should only be sent after owner scope and quote approval. California contracting rules differ from Arizona; revisit before advertising there.

## Local development
```sh
pip install -r requirements.txt
python app.py
```
Heroku uses the Procfile `web: gunicorn app:app`.

## Licensing and pricing safeguards
Arizona Registrar of Contractors generally requires a contractor license when total labor + materials reach $1,000 or permits are necessary. Unlicensed advertisements must say **Not a Licensed Contractor**. The displayed categories are subject to individual eligibility and safety screening. No powered gate electrical work, structural changes, regulated plumbing, hardwired electrical or high-tension garage springs are offered. Do not split a large job into smaller contracts to evade licensing. Service/price claims must be revalidated before launch. References: https://roc.az.gov/license-classifications-page and https://roc.az.gov/news/changes-arizona-law-regarding-advertising-requirements-contractors ; local pricing references https://triplebgaragedoors.com/how-much-does-it-cost-to-fix-a-broken-gate/ and https://kphandymanaz.com/doors/.
