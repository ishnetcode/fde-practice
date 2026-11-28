# tests/test_ingest_api.py
from fastapi.testclient import TestClient

from fde_practice.ingest_api import app

client = TestClient(app)
# No fixture needed yet: this app has no state to reset. That changes in Part 2.

VALID_FILE = "policy_id|holder|premium|start_date\nP1 | Jane Smith | 450.00 | 15/09/2026\n"
# A tiny file: a header plus one valid line. `\n` is a newline inside the string.

INVALID_FILE = ("report.pdf", b"%PDF-1.4", "application/pdf")

def test_valid_file_is_accepted():
    response = client.post(
        "/ingest/policies",
        files={"file": ("policies.txt", VALID_FILE, "text/plain")},
    )
    # files= sends a multipart upload, like MultipartFormDataContent in C#.
    # The key "file" must match the endpoint's parameter name.
    # The tuple is (filename, content, content_type).

    assert response.status_code == 200
    assert response.json() == {"accepted": 1, "rejected": 0, "errors": []}
    
    
def test_invalid_file_is_415():
    response = client.post(
        "/ingest/policies",
        files={"file": ("report.pdf", b"%PDF-1.4", "application/pdf")},
    )

    assert response.status_code == 415
    
    
def test_invalid_file_content_is_422():
    response = client.post(
        "/ingest/policies",
        files={"file": ("data.txt", b"\xff\xfe\x00", "text/plain")},
    )

    assert response.status_code == 422