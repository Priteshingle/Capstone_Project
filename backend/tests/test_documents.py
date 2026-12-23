
from app.security.dependencies import get_current_admin

def test_upload_document(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "test_company.pdf",
                b"Fake PDF content for testing",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["filename"] == "test_company.pdf"
    assert result["chunks_added"] == 2
    assert result["status"] == "processed"


def test_list_documents(test_environment, tmp_path):

    client = test_environment["client"]

    # Create an original local company file
    data_dir = tmp_path / "data"
    data_dir.mkdir(exist_ok=True)

    (data_dir / "company_policy.pdf").write_bytes(
        b"Test PDF content"
    )

    # Create a transcript that should be excluded
    (data_dir / "transcript.txt").write_text(
        "Test transcript"
    )

    response = client.get(
        "/api/v1/documents/"
    )

    assert response.status_code == 200

    result = response.json()

    assert "uploaded_documents" in result
    assert "local_documents" in result

    local_names = [
        document["filename"]
        for document in result["local_documents"]
    ]

    assert "company_policy.pdf" in local_names
    assert "transcript.txt" not in local_names


def test_delete_document(test_environment):

    client = test_environment["client"]
    database = test_environment["database"]

    # First upload a document
    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "delete_test.pdf",
                b"Test PDF content",
                "application/pdf"
            )
        }
    )

    assert upload_response.status_code == 200

    document_id = upload_response.json()["document_id"]

    document = database["documents"].find_one({
        "document_id": document_id
    })

    assert document is not None

    # Verify physical file exists
    from pathlib import Path

    file_path = Path(document["storage_path"])

    assert file_path.exists()

    # Delete document
    response = client.delete(
        f"/api/v1/documents/{document_id}"
    )

    assert response.status_code == 200

    # Verify MongoDB deletion
    assert database["documents"].find_one({
        "document_id": document_id
    }) is None

    # Verify physical file deletion
    assert not file_path.exists()


def test_delete_nonexistent_document(test_environment):

    client = test_environment["client"]

    response = client.delete(
        "/api/v1/documents/invalid-document-id"
    )

    assert response.status_code == 404


def test_employee_cannot_upload(test_environment):

    from app.main import app
    from app.security.dependencies import get_current_user

    client = test_environment["client"]

    # Remove direct admin dependency override
    app.dependency_overrides.pop(
        get_current_admin,
        None
    )

    # Authenticate as employee
    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": str(test_environment["user_id"]),
        "email": "employee@test.com",
        "role": "user"
    }

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "test.pdf",
                b"Test content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 403