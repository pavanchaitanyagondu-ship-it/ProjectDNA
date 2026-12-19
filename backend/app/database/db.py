"""Engine/session setup and seeding of the illustrative project dataset."""
import json
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import config
from app.database.models import Base, ExampleProject

engine = create_engine(config.DATABASE_URL, connect_args={"check_same_thread": False}
                       if config.DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session():
    return SessionLocal()


def init_db():
    Base.metadata.create_all(engine)
    seed_example_projects()


def seed_example_projects():
    path = config.BACKEND_DIR / "data" / "example_projects.json"
    if not path.exists():
        return
    records = json.loads(path.read_text(encoding="utf-8"))
    with SessionLocal() as s:
        for r in records:
            if not s.get(ExampleProject, r["id"]):
                s.add(ExampleProject(id=r["id"], title=r["title"],
                                     description=r["description"], domain=r.get("domain", "")))
        s.commit()
