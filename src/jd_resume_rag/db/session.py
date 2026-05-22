from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from jd_resume_rag.core.config import get_settings
from jd_resume_rag.db.models import Base


def create_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    url = database_url or get_settings().database_url
    engine = create_engine(url, future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
