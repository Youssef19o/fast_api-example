import base64
from datetime import datetime, timezone
import json
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from typing import Annotated, Generic, Optional, TypeVar

from fastapi.concurrency import asynccontextmanager

from pydantic import BaseModel
from sqlmodel import Field, SQLModel, Session, create_engine, select

class Campaign(SQLModel, table=True):
    campaign_id: int  = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: datetime | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=True, index=True)

class CampaignCreate(SQLModel):
    name: str
    due_date: datetime | None = None


sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connection_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connection_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
sessionDEP = Annotated[Session, Depends(get_session)]        

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                Campaign(name="summer launch", due_date=datetime.now()),
                Campaign(name="Black friday", due_date=datetime.now())
            ])
            session.commit()
    yield

app = FastAPI(root_path="/api/v1" , lifespan=lifespan)

@app.get("/")
async def root():  
    return {"message": "i am coming u son of a gun??!"} 

T = TypeVar("T")

class Response(BaseModel , Generic[T]): 
    campaigns: T

class ResponseList(BaseModel , Generic[T]): 
    campaigns: T
    next: Optional[str] 
    
def encode_cursor(value):
    raw = json.dumps({"id": value})
    return base64.urlsafe_b64encode(raw.encode()).decode()

def decode_cursor(value):
    try:
        raw = base64.urlsafe_b64decode(value.encode()).decode()
        payload = json.loads(raw)
        return payload.get("id", 0)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid cursor")

@app.get("/campaigns", response_model=ResponseList[list[Campaign]])
async def read_campaigns(request: Request, session: sessionDEP, cursor: Optional[str] = Query(None), limit: int = Query(20, ge=1)):

    cursor_id = 0

    if cursor:
        cursor_id = decode_cursor(cursor)

    data = session.exec(select(Campaign).order_by(Campaign.campaign_id).where(Campaign.campaign_id > cursor_id).limit(limit+1)).all()
    
    base_url = str(request.url).split("?")[0]

    next_url = None

    if len(data) > limit:
        next_cursor = encode_cursor(data[:limit][-1].campaign_id)    
        next_url = f"{base_url}?cursor={next_cursor}&limit={limit}" 
    

    return {
        "next": next_url,
        "campaigns": data[:limit]    
    }

@app.get("/campaigns/{id}", response_model=Response[Campaign])
async def read_campaign(id: int, session: sessionDEP):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return {"campaigns": data}

@app.post("/campaigns", status_code=201, response_model=Response[Campaign])
async def create_campaign(campaign_create: CampaignCreate, session: sessionDEP):
    db_campaign = Campaign.model_validate(campaign_create)
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return {"campaigns": db_campaign}

@app.put("/campaigns/{id}", response_model=Response[Campaign])
async def update_campaign(id: int, campaign_update: CampaignCreate, session: sessionDEP):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404, detail="Campaign not found")
    data.name = campaign_update.name
    data.due_date = campaign_update.due_date
    session.add(data)
    session.commit()
    session.refresh(data)
    return {"campaigns": data} 
    
@app.delete("/campaigns/{id}", status_code=204)
async def delete_campaign(id: int, session: sessionDEP):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404, detail="Campaign not found")
    session.delete(data)
    session.commit()