from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./hcp_crm.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=False, default="")
    specialty = Column(String(255), nullable=False, default="")
    product = Column(String(255), nullable=False, default="")
    notes = Column(Text, nullable=False, default="")
    next_step = Column(String(255), nullable=False, default="")
    interaction_type = Column(String(255), nullable=False, default="Call")
    interaction_date = Column(String(50), nullable=False, default="")
    interaction_time = Column(String(50), nullable=False, default="")
    attendees = Column(String(255), nullable=False, default="")
    topic_discussed = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    ensure_columns()


def ensure_columns():
    inspector = inspect(engine)
    if "interactions" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("interactions")}
    with engine.begin() as connection:
        if "interaction_type" not in existing_columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN interaction_type VARCHAR(255) NOT NULL DEFAULT 'Call'"))
        if "interaction_date" not in existing_columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN interaction_date VARCHAR(50) NOT NULL DEFAULT ''"))
        if "interaction_time" not in existing_columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN interaction_time VARCHAR(50) NOT NULL DEFAULT ''"))
        if "attendees" not in existing_columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN attendees VARCHAR(255) NOT NULL DEFAULT ''"))
        if "topic_discussed" not in existing_columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN topic_discussed TEXT NOT NULL DEFAULT ''"))


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
