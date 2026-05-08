import os
from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker


Base = declarative_base()


def get_database_url() -> str:
  """
  Returns the database URL.

  Defaults to a local SQLite file for easy hackathon setup.
  Can be overridden with DATABASE_URL, e.g.:
  postgresql://user:password@host:5432/policylens
  """
 #replaced with PostgreSQL
  return os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:1234@localhost:5432/policylens"
)


engine = create_engine(
  get_database_url(),
  connect_args={"check_same_thread": False} if get_database_url().startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class PolicyAnalysis(Base):
  __tablename__ = "policies"

  id = Column(Integer, primary_key=True, index=True)
  domain = Column(String(255), index=True, nullable=False)
  root_domain = Column(String(255), index=True, nullable=False)
  policy_url = Column(Text, nullable=True)
  policy_hash = Column(String(128), nullable=True)

  privacy_score = Column(Float, nullable=True)
  risk_level = Column(String(32), nullable=True)

  trackers = Column(JSON, nullable=True)
  trackers_count = Column(Integer, nullable=True)

  fingerprinting_detected = Column(Boolean, default=False)
  fingerprinting_techniques = Column(JSON, nullable=True)

  data_collected = Column(JSON, nullable=True)
  data_shared_with = Column(JSON, nullable=True)
  reasons = Column(JSON, nullable=True)
  summary = Column(Text, nullable=True)

  analysis_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)


def init_db() -> None:
  Base.metadata.create_all(bind=engine)


def get_db() -> Session:
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()

