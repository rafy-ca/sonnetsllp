# Sonnets Consultancy LLP Website

A production-ready starter website for **Sonnets Consultancy LLP** with:
- Homepage featuring services, partners, and a general inquiry form
- Individual service pages with dedicated purchase/inquiry forms
- SQLite-backed persistence of all form submissions

## Tech Stack
- Python + Flask
- SQLite database file (`data/inquiries.db`)
- Server-rendered HTML templates + custom CSS

## Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app/app.py
```

Open: `http://localhost:8000`

## Project Structure
```text
app/
  app.py
  templates/
    base.html
    home.html
    service.html
    404.html
  static/css/styles.css
data/
requirements.txt
```

## Database
On startup, the app auto-creates `data/inquiries.db` with table `inquiries`.

Columns:
- `inquiry_type` (`general` or `service`)
- `service_slug` (null for homepage inquiry)
- `name`, `email`, `phone`, `company`, `message`
- `created_at`

## Hostinger Deployment Notes
Hostinger shared hosting often uses hPanel with Python app support (or Node/PHP-centric hosting tiers). If Python app hosting is enabled:
1. Upload this repository contents.
2. Create/point Python app entry to `app/app.py` and WSGI callable `app`.
3. Install dependencies from `requirements.txt`.
4. Ensure writable `data/` directory.
5. Set a strong `secret_key` in production.

If your plan does not support Python apps natively, consider:
- upgrading to a Python-capable plan, or
- hosting this Flask app on a VPS/container and pointing your domain/subdomain there.
