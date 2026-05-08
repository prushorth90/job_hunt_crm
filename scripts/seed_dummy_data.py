from __future__ import annotations

import os
import sys
from datetime import UTC, datetime, timedelta

BACKEND_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_PATH not in sys.path:
    sys.path.insert(0, BACKEND_PATH)

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Application, Contact, Interview, Note


def main() -> None:
    with SessionLocal() as db:
        company = "Expedia"

        existing = (
            db.execute(select(Application).where(Application.company == company).order_by(Application.updated_at.desc()).limit(1))
            .scalars()
            .first()
        )
        if existing:
            app = existing
        else:
            app = Application(
                company=company,
                role_title="Backend Software Engineer (Platform)",
                job_url="https://example.com/expedia-role",
                job_description="Build scalable backend services, API design, microservices, observability, and reliability.",
                location="Remote",
                stage="screening",
                source="referral",
            )
            db.add(app)
            db.flush()

        db.add(
            Contact(
                application_id=app.id,
                name="Taylor Recruiter",
                email="taylor@example.com",
                role="recruiter",
                notes="Mentioned focus on distributed systems and ownership.",
            )
        )
        db.add(
            Note(
                application_id=app.id,
                content="Phone screen: emphasized API design, debugging production issues, and collaboration with SRE.",
            )
        )
        db.add(
            Interview(
                application_id=app.id,
                interview_type="technical_screen",
                scheduled_at=datetime.now(UTC) + timedelta(days=1),
                timezone="UTC",
                interviewer_names="Alex (Sr Eng), Morgan (Staff Eng)",
                notes="Expect system design + a coding exercise.",
            )
        )

        db.commit()

    print("Seeded dummy Expedia application data.")


if __name__ == "__main__":
    main()
