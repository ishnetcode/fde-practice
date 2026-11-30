from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, UploadFile
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, select

from fde_practice.database import PolicyRecord, create_db_and_tables, get_session
from fde_practice.policy_parser import parse_policy_lines


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    # Runs ONCE, when the app starts: create any missing tables.
    yield
    # The app serves requests while paused here. Code after the yield would run
    # at shutdown. Same yield pattern again, at the scale of the whole app.
    # Like code in Program.cs before app.Run(), plus a shutdown hook.



app = FastAPI(title="Policy Ingest Service", lifespan=lifespan)
# Register the startup/shutdown function with the app.

SessionDep = Annotated[Session, Depends(get_session)]
# One session per request, from get_session. The same Annotated pattern as StoreDep on Day 4.


ALLOWED_TYPES = {"text/plain", "text/csv"}

class IngestResult(BaseModel):
    accepted: int
    rejected: int
    errors: list[str]
    

@app.post("/ingest/policies", response_model=IngestResult)
async def ingest_policies(file: UploadFile, response: Response, session: SessionDep):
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
    
    incoming_ids = [record["policy_id"] for record in records]
    
    existing_ids = set(
        session.exec(
            select(PolicyRecord.policy_id).where(col(PolicyRecord.policy_id).in_(incoming_ids))
        ).all()
    )
    
    
    new_records = []
    seen_in_file: set[str] = set()
    
    for record in records:
        policy_id = record["policy_id"]
        if policy_id in existing_ids or policy_id in seen_in_file:
            errors.append(f"policy {policy_id}: already exists")
            continue
        # A duplicate, either already in the database or earlier in this same
        # file: report it and skip it.
        seen_in_file.add(policy_id)
        new_records.append(record)

    session.add_all([PolicyRecord(**record) for record in new_records])
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        # Undo the failed transaction so the session is usable again.
        raise HTTPException(
            status_code=409,
            detail="Another upload saved some of these policies at the same moment. Please retry.",
        ) from None
    
    if not new_records and errors: 
        response.status_code = 422
    
    return IngestResult(accepted=len(new_records), rejected=len(errors), errors=errors)


@app.get("/policies", response_model=list[PolicyRecord])
def list_policies(session: SessionDep):
    # Plain def, because the SQLModel session here is synchronous (blocking)
    # code, so FastAPI runs it on the thread pool. That's the Day 3 rule.

    return session.exec(select(PolicyRecord)).all()
    # select(PolicyRecord) builds "SELECT ... FROM policyrecord", like
    # context.Policies. exec runs it, and .all() returns a 