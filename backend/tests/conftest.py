import os
import tempfile
import shutil
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.initial_data import init_db
from app.config import settings
import app.main as main_module
import app.initial_data as initial_data_module
import app.rag.vector_store as vs_module

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    test_chroma_dir = tempfile.mkdtemp(prefix="test_chroma_")
    test_upload_dir = tempfile.mkdtemp(prefix="test_uploads_")
    orig_chroma_dir = settings.CHROMA_PERSIST_DIR
    orig_upload_dir = settings.UPLOAD_DIR
    orig_llm_provider = settings.LLM_PROVIDER
    orig_testing_env = os.environ.get("TESTING")
    orig_main_engine = main_module.engine
    orig_main_session = main_module.SessionLocal
    orig_init_engine = initial_data_module.engine

    os.environ["TESTING"] = "1"
    settings.LLM_PROVIDER = "mock"
    settings.CHROMA_PERSIST_DIR = test_chroma_dir
    settings.UPLOAD_DIR = test_upload_dir
    vs_module._vector_store_instance = None
    main_module.engine = engine
    main_module.SessionLocal = TestingSessionLocal
    initial_data_module.engine = engine

    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    init_db(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)
    main_module.engine = orig_main_engine
    main_module.SessionLocal = orig_main_session
    initial_data_module.engine = orig_init_engine
    settings.CHROMA_PERSIST_DIR = orig_chroma_dir
    settings.UPLOAD_DIR = orig_upload_dir
    settings.LLM_PROVIDER = orig_llm_provider
    if orig_testing_env is None:
        os.environ.pop("TESTING", None)
    else:
        os.environ["TESTING"] = orig_testing_env
    vs_module._vector_store_instance = None
    shutil.rmtree(test_chroma_dir, ignore_errors=True)
    shutil.rmtree(test_upload_dir, ignore_errors=True)


@pytest.fixture(scope="function")
def db_session():
    orig_threshold = settings.SIMILARITY_THRESHOLD
    orig_top_k = settings.TOP_K
    orig_chunk_size = settings.CHUNK_SIZE
    orig_chunk_overlap = settings.CHUNK_OVERLAP

    connection = engine.connect()
    transaction = connection.begin()
    db = TestingSessionLocal(bind=connection)
    try:
        yield db
    finally:
        db.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()
        settings.SIMILARITY_THRESHOLD = orig_threshold
        settings.TOP_K = orig_top_k
        settings.CHUNK_SIZE = orig_chunk_size
        settings.CHUNK_OVERLAP = orig_chunk_overlap


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
