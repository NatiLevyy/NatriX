"""SQLite database engine, session management, and initialization."""

from pathlib import Path

from sqlmodel import SQLModel, Session, create_engine

# Database file location: project_root/data/natrix.db
_DB_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_DB_PATH = _DB_DIR / "natrix.db"

DATABASE_URL = f"sqlite:///{_DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)


def get_session() -> Session:
    """Create a new database session."""
    return Session(engine)


# FTS5 virtual table definitions for full-text search
_FTS5_TABLES = [
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS skills_fts USING fts5(
        name, description, content, tags, category,
        content_rowid='rowid'
    );
    """,
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS projects_fts USING fts5(
        name, description, notes, tech_stack,
        content_rowid='rowid'
    );
    """,
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS prompts_fts USING fts5(
        name, description, content, tags, category,
        content_rowid='rowid'
    );
    """,
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts USING fts5(
        title, content, tags, category,
        content_rowid='rowid'
    );
    """,
]


def init_db() -> None:
    """Create all tables (SQLModel + FTS5) and ensure data directory exists."""
    _DB_DIR.mkdir(parents=True, exist_ok=True)

    # Import all models so SQLModel.metadata knows about them
    import natrix.models.skill  # noqa: F401
    import natrix.models.project  # noqa: F401
    import natrix.models.prompt  # noqa: F401
    import natrix.models.mcp_server  # noqa: F401
    import natrix.models.task  # noqa: F401
    import natrix.models.knowledge  # noqa: F401
    import natrix.models.agent_event  # noqa: F401
    import natrix.models.agent_span  # noqa: F401
    import natrix.models.entity_relation  # noqa: F401

    SQLModel.metadata.create_all(engine)

    # Create FTS5 virtual tables (SQLite-specific, not managed by SQLModel)
    from sqlmodel import text

    with engine.connect() as conn:
        for fts_sql in _FTS5_TABLES:
            conn.execute(text(fts_sql))
        conn.commit()
