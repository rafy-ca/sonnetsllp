from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "inquiries.db"

SERVICES: Dict[str, Dict[str, str]] = {
    "tax-advisory": {
        "title": "Tax Advisory & Compliance",
        "summary": "End-to-end guidance for GST, income tax planning, and regulatory compliance.",
        "description": "Our tax advisory practice helps you reduce risk while improving financial predictability. We support GST registration and returns, TDS/TCS workflow setup, advance tax planning, and annual filing strategy for companies, LLPs, and professionals.",
        "highlights": "GST & direct tax planning • Return filing calendars • Tax notices support",
    },
    "llp-incorporation": {
        "title": "LLP Incorporation & Secretarial",
        "summary": "From name reservation to compliance calendar management for LLPs.",
        "description": "We simplify LLP setup and ongoing governance with a transparent, milestone-driven process. From drafting incorporation documents to designated partner compliance and annual filings, we make legal formalities straightforward.",
        "highlights": "Name approval • Incorporation filing • Annual ROC compliance",
    },
    "virtual-cfo": {
        "title": "Virtual CFO Services",
        "summary": "Strategic finance leadership for growing businesses at a fraction of full-time cost.",
        "description": "Our virtual CFO engagement gives founders and leadership teams access to budgeting, MIS dashboards, cash flow governance, investor reporting, and performance reviews to drive stronger decision-making.",
        "highlights": "Monthly MIS • Cash-flow oversight • Investor-ready reporting",
    },
    "audit-assurance": {
        "title": "Audit & Assurance",
        "summary": "Independent audits and controls assessment for stronger credibility.",
        "description": "We deliver process-oriented audits tailored to your industry and lifecycle stage. Our audit and assurance services focus on compliance, risk identification, and practical improvements to internal controls.",
        "highlights": "Statutory audit support • Internal control reviews • Risk recommendations",
    },
}

PARTNERS = [
    {
        "name": "CA Raghav Sharma",
        "role": "Co-Founder & Tax Lead",
        "bio": "12+ years in direct and indirect taxation for SMEs, start-ups, and family businesses.",
    },
    {
        "name": "CS Priya Menon",
        "role": "Co-Founder & Compliance Lead",
        "bio": "Specialist in LLP and company secretarial practice with robust ROC experience.",
    },
    {
        "name": "CMA Karan Vyas",
        "role": "Financial Strategy Partner",
        "bio": "Advises growth-stage companies on cash-flow, MIS systems, and performance controls.",
    },
]


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = "replace-this-in-production"

    def get_db() -> sqlite3.Connection:
        if "db" not in g:
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
            g.db = sqlite3.connect(DB_PATH)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_: object | None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db() -> None:
        db = sqlite3.connect(DB_PATH)
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inquiry_type TEXT NOT NULL,
                service_slug TEXT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                company TEXT,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.commit()
        db.close()

    init_db()

    @app.context_processor
    def inject_globals() -> Dict[str, object]:
        return {"services": SERVICES, "company_name": "Sonnets Consultancy LLP"}

    @app.route("/")
    def home() -> str:
        return render_template("home.html", partners=PARTNERS)

    @app.post("/contact")
    def contact() -> str:
        payload = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "company": request.form.get("company", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        if not payload["name"] or not payload["email"] or not payload["message"]:
            flash("Please complete name, email, and message before submitting.", "error")
            return redirect(url_for("home"))

        db = get_db()
        db.execute(
            """
            INSERT INTO inquiries (inquiry_type, service_slug, name, email, phone, company, message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "general",
                None,
                payload["name"],
                payload["email"],
                payload["phone"],
                payload["company"],
                payload["message"],
            ),
        )
        db.commit()
        flash("Thank you! Your message has been recorded. We will contact you shortly.", "success")
        return redirect(url_for("home"))

    @app.route("/services/<slug>")
    def service_page(slug: str) -> str:
        service = SERVICES.get(slug)
        if service is None:
            return render_template("404.html"), 404
        return render_template("service.html", slug=slug, service=service)

    @app.post("/services/<slug>/inquiry")
    def service_inquiry(slug: str) -> str:
        service = SERVICES.get(slug)
        if service is None:
            return render_template("404.html"), 404

        payload = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "company": request.form.get("company", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        if not payload["name"] or not payload["email"] or not payload["message"]:
            flash("Please complete name, email, and requirement details before submitting.", "error")
            return redirect(url_for("service_page", slug=slug))

        db = get_db()
        db.execute(
            """
            INSERT INTO inquiries (inquiry_type, service_slug, name, email, phone, company, message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "service",
                slug,
                payload["name"],
                payload["email"],
                payload["phone"],
                payload["company"],
                payload["message"],
            ),
        )
        db.commit()
        flash(f"Thanks! Your inquiry for {service['title']} has been recorded.", "success")
        return redirect(url_for("service_page", slug=slug))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
