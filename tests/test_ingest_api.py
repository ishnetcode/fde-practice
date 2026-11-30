# tests/test_ingest_api.py
# from fde_practice.ingest_api import app as ingest_app


VALID_FILE = "policy_id|holder|premium|start_date\nP1 | Jane Smith | 450.00 | 15/09/2026\n"
# A tiny file: a header plus one valid line. `\n` is a newline inside the string.
DUPLICATE_POLICY_FILE = "policy_id|holder|premium|start_date\nP1 | Jane Smith | 450.00 | 15/09/2026\nP1 | Janes Smiths | 4509.00 | 16/09/2026\n"

INVALID_FILE = ("report.pdf", b"%PDF-1.4", "application/pdf")

def test_valid_file_is_accepted(ingest_client):
    response = ingest_client.post(
        "/ingest/policies",
        files={"file": ("policies.txt", VALID_FILE, "text/plain")},
    )
    # files= sends a multipart upload, like MultipartFormDataContent in C#.
    # The key "file" must match the endpoint's parameter name.
    # The tuple is (filename, content, content_type).

    assert response.status_code == 200
    assert response.json() == {"accepted": 1, "rejected": 0, "errors": []}
    
    
def test_invalid_file_is_415(ingest_client):
    response = ingest_client.post(
        "/ingest/policies",
        files={"file": ("report.pdf", b"%PDF-1.4", "application/pdf")},
    )

    assert response.status_code == 415
    
    
def test_invalid_file_content_is_422(ingest_client):
    response = ingest_client.post(
        "/ingest/policies",
        files={"file": ("data.txt", b"\xff\xfe\x00", "text/plain")},
    )

    assert response.status_code == 422
    
def test_uploading_same_file_twice_rejects_duplicates(ingest_client):
    upload = {"file": ("policies.txt", VALID_FILE, "text/plain")}
    # Build the upload once and reuse it, so both requests send exactly the same file.

    first = ingest_client.post("/ingest/policies", files=upload)
    assert first.status_code == 200
    assert first.json()["accepted"] == 1
    
    second = ingest_client.post("/ingest/policies", files=upload)
    # Second upload of the SAME file: P1 now exists in the database.

    assert second.status_code == 422
    # Nothing new was saved, and there's an error: your 422 rule.

    assert second.json() == {
        "accepted": 0,
        "rejected": 1,
        "errors": ["policy P1: already exists"],
    }
    
def test_duplicate_policy_in_same_file_is_rejected(ingest_client):
    upload = {"file": ("policies.txt", DUPLICATE_POLICY_FILE, "text/plain")}
        # Build the upload once and reuse it, so both requests send exactly the same file.
    
    first = ingest_client.post("/ingest/policies", files=upload)
    assert first.status_code == 200
    assert first.json()["accepted"] == 1
    assert first.json() == {
        "accepted": 1,
        "rejected": 1,
        "errors": ["policy P1: already exists"],
    }
        