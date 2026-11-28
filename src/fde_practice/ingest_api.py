from fastapi import FastAPI, HTTPException, Response, UploadFile
from pydantic import BaseModel
from fde_practice.policy_parser import parse_policy_lines

app = FastAPI(title="Policy Ingest Service")

ALLOWED_TYPES = {"text/plain", "text/csv"}

class IngestResult(BaseModel):
    accepted: int
    rejected: int
    errors: list[str]
    

@app.post("/ingest/policies", response_model=IngestResult)
async def ingest_policies(file: UploadFile, response: Response):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{file.content_type}'. Upload a .txt or .csv file.",
        )
        
    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=422,
            detail="File is not valid UTF-8 text.",
        ) from None
    records, errors = parse_policy_lines(text)
    
    if not records and errors:
        response.status_code = 422
    
    return IngestResult(accepted=len(records), rejected=len(errors), errors=errors)