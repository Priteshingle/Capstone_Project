
import pytest
import mongomock

from fastapi.testclient import TestClient

from bson import ObjectId

from app.main import app
from app.security.password import hash_password
from app.security.dependencies import (
    get_current_user,
    get_current_admin
)


class FakeRAG:

    def __init__(self):
        self.documents = {}

    def add_uploaded_document(
        self,
        file_path,
        document_id,
        original_filename
    ):
        vector_ids = [
            f"{document_id}_chunk_1",
            f"{document_id}_chunk_2"
        ]

        self.documents[document_id] = vector_ids

        return vector_ids

    def remove_uploaded_document(self, vector_ids):

        for document_id, ids in list(self.documents.items()):

            if ids == vector_ids:
                del self.documents[document_id]
                return len(vector_ids)

        return 0

    def query(self, question):

        return {
            "answer": "Test company answer.",
            "sources": []
        }


@pytest.fixture
def test_environment(tmp_path, monkeypatch):

    # Prevent real application startup and database connection
    app.router.on_startup.clear()
    app.router.on_shutdown.clear()

    monkeypatch.chdir(tmp_path)

    # Separate temporary MongoDB database
    # Separate temporary MongoDB database
    client = mongomock.MongoClient()
    database = client["company_rag_test"]

    # Create unique email index
    database["users"].create_index(
        "email",
        unique=True
    )

    app.state.database = database

    # Mock RAG pipeline
    rag = FakeRAG()
    app.state.rag = rag

    # Create test employee
    user_id = ObjectId()

    database["users"].insert_one({
        "_id": user_id,
        "email": "employee@test.com",
        "password": hash_password("Employee123"),
        "role": "user"
    })

    # Create test admin
    admin_id = ObjectId()

    database["users"].insert_one({
        "_id": admin_id,
        "email": "admin@test.com",
        "password": hash_password("Admin12345"),
        "role": "admin"
    })

    # Override authentication dependencies
    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": str(user_id),
        "email": "employee@test.com",
        "role": "user"
    }

    app.dependency_overrides[get_current_admin] = lambda: {
        "user_id": str(admin_id),
        "email": "admin@test.com",
        "role": "admin"
    }

    # Do not use TestClient as a context manager:
    # application startup is intentionally disabled.
    test_client = TestClient(app)

    yield {
        "client": test_client,
        "database": database,
        "rag": rag,
        "user_id": user_id,
        "admin_id": admin_id
    }

    test_client.close()
    app.dependency_overrides.clear()
    client.close()
