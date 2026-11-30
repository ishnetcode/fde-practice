import os
from datetime import date
from decimal import Decimal

from sqlmodel import Field, Session, SQLModel, create_engine


class PolicyRecord(SQLModel, table=True):
    # table=True makes this a database table, like an EF Core entity class.
    # Without it, a SQLModel class is just a Pydantic model.

    id: int | None = Field(default=None, primary_key=True)
    # Primary key. None before saving; the database fills it in on insert
    # (an identity column, like [Key] with auto-increment).

    policy_id: str = Field(index=True, unique=True)
    # index=True creates a database index, since we'll look policies up by this.

    holder: str
    premium: Decimal = Field(max_digits=10, decimal_places=2)
    # Stored as an exact decimal column, like [Precision(10, 2)] in EF Core.
    # Never use float for money, in the database too.

    start_date: date


DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///policies.db")
# Read the connection string from an environment variable, with a SQLite file as
# the default. Like reading ConnectionStrings from configuration. In Part 3, Docker
# sets this to a Postgres URL, and no code changes.

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
# The engine manages database connections (the connection pool), roughly the
# provider setup behind a DbContext. The check_same_thread setting is only needed
# for SQLite, because FastAPI may use a connection from more than one thread.
# `a if condition else b` is Python's ternary, from Day 5.


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)
    # Create every table=True table that doesn't exist yet, like
    # Database.EnsureCreated() in EF Core. (For real schema changes, Python's
    # equivalent of EF migrations is Alembic, which we'll leave for later.)


def get_session():
    with Session(engine) as session:
        yield session
    # A dependency provider: a Session is the unit of work, like a DbContext.
    # `with` closes it automatically afterwards.