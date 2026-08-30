import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from backend.app.database.session import Base, init_db
import backend.app.config
import backend.app.database.session

# Define test settings
class TestSettings(backend.app.config.Settings):
    database_url: str = "sqlite:///:memory:"
    llm_provider: str = "none"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    allowed_origins: str = "http://localhost:5173"

@pytest.fixture(scope="session", autouse=True)
def override_settings():
    test_settings = TestSettings()
    # Patch the get_settings function
    orig_get_settings = backend.app.config.get_settings
    backend.app.config.get_settings = lambda: test_settings
    
    # Re-create engine and SessionLocal with memory database and StaticPool
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True
    )
    test_SessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, future=True)
    
    backend.app.database.session.engine = test_engine
    backend.app.database.session.SessionLocal = test_SessionLocal
    
    # Initialize the database (imports models and creates all tables)
    init_db()
    
    yield test_settings
    
    backend.app.config.get_settings = orig_get_settings

@pytest.fixture(autouse=True)
def clean_db():
    # Before each test, delete all records from all tables to ensure test isolation
    from backend.app.database.session import SessionLocal
    from backend.app.models import (
        AIInvestigation,
        AuditLog,
        BankTransaction,
        ExceptionRecord,
        Invoice,
        Payment,
        ReconciliationResult,
        ReviewDecision,
        Settlement,
    )
    db = SessionLocal()
    for model in [
        ReviewDecision,
        AIInvestigation,
        ExceptionRecord,
        ReconciliationResult,
        BankTransaction,
        Invoice,
        Settlement,
        Payment,
        AuditLog,
    ]:
        db.execute(model.__table__.delete())
    db.commit()
    db.close()

@pytest.fixture
def db():
    from backend.app.database.session import SessionLocal
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from backend.app.main import app
    return TestClient(app)
