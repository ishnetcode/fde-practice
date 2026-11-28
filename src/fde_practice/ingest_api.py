from fastapi import FastAPI, UploadFile
from pydantic import BaseModel
from fde_practice.policy_parser import parse_policy_lines

app = FastAPI(title="Policy Ingest Service")

class IngestResult(BaseModel):
    accepted: int
    rejected: int
    errors: list[str]
    

@app.post("/ingest/policies", response_model=IngestResult)
async def ingest_policies(file: UploadFile):
    content = await file.read()
    text = content.decode("utf-8")
    records, errors = parse_policy_lines(text)
    return IngestResult(accepted=len(records), rejected=len(errors), errors=errors)