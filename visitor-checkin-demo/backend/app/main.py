"""FastAPI entry point: exposes the local REST API consumed by React."""
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload
from .database import Base, SessionLocal, engine, get_db
from .models import Business, Host, Visit, Visitor
from .schemas import BusinessOut, DashboardStats, HostOut, VisitCreate, VisitOut, VisitorCreate, VisitorOut
from .seed import seed_database

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_database(db)
    yield

app = FastAPI(title="Visitor Check-In Demo API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])

def visit_query():
    return select(Visit).options(joinedload(Visit.visitor), joinedload(Visit.host), joinedload(Visit.business))

@app.get("/health")
def health(): return {"status": "ok", "mode": "local-demo"}

@app.get("/api/visitors/search", response_model=VisitorOut)
def search_visitor(email: str = Query(min_length=3), db: Session = Depends(get_db)):
    visitor = db.scalar(select(Visitor).where(func.lower(Visitor.email) == email.strip().lower()))
    if not visitor: raise HTTPException(404, "Visitor not found")
    return visitor

@app.get("/api/visitors/{visitor_id}", response_model=VisitorOut)
def get_visitor(visitor_id: int, db: Session = Depends(get_db)):
    visitor = db.get(Visitor, visitor_id)
    if not visitor: raise HTTPException(404, "Visitor not found")
    return visitor

@app.post("/api/visitors", response_model=VisitorOut, status_code=201)
def create_visitor(payload: VisitorCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Visitor).where(func.lower(Visitor.email) == str(payload.email).lower()))
    # Keep the demo flow repeatable: submitting the same fictional profile again is idempotent.
    if existing:
        if existing.full_name.lower() == payload.full_name.lower() and existing.company.lower() == payload.company.lower():
            return existing
        raise HTTPException(409, "A visitor with this email already exists")
    visitor = Visitor(**payload.model_dump(mode="json"))
    db.add(visitor); db.commit(); db.refresh(visitor)
    return visitor

@app.get("/api/hosts", response_model=list[HostOut])
def hosts(db: Session = Depends(get_db)): return db.scalars(select(Host).where(Host.active).order_by(Host.name)).all()

@app.get("/api/businesses", response_model=list[BusinessOut])
def businesses(db: Session = Depends(get_db)): return db.scalars(select(Business).where(Business.active).order_by(Business.name)).all()

@app.post("/api/visits", response_model=VisitOut, status_code=201)
def create_visit(payload: VisitCreate, db: Session = Depends(get_db)):
    if not db.get(Visitor, payload.visitor_id): raise HTTPException(404, "Visitor not found")
    if not db.get(Host, payload.host_id): raise HTTPException(404, "Host not found")
    if not db.get(Business, payload.business_id): raise HTTPException(404, "Business not found")
    now = datetime.now()
    visit = Visit(id=str(uuid4()), **payload.model_dump(), visit_date=now.date(), check_in_time=now)
    db.add(visit); db.commit()
    # FUTURE INTEGRATION: An authorized enterprise visitor-management API could be called here after security approval.
    return db.scalar(visit_query().where(Visit.id == visit.id))

@app.get("/api/visits/recent", response_model=list[VisitOut])
def recent_visits(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    return db.scalars(visit_query().order_by(Visit.check_in_time.desc()).limit(limit)).unique().all()

@app.get("/api/visits/{visit_id}", response_model=VisitOut)
def get_visit(visit_id: str, db: Session = Depends(get_db)):
    visit = db.scalar(visit_query().where(Visit.id == visit_id))
    if not visit: raise HTTPException(404, "Visit not found")
    return visit

@app.get("/api/dashboard/stats", response_model=DashboardStats)
def stats(db: Session = Depends(get_db)):
    return {"total_visitors": db.scalar(select(func.count(Visitor.id))) or 0, "todays_visits": db.scalar(select(func.count(Visit.id)).where(Visit.visit_date == date.today())) or 0}

# In the hosted Docker image, FastAPI also serves the compiled React application.
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="frontend-assets")

@app.get("/{frontend_path:path}", include_in_schema=False)
def frontend(frontend_path: str):
    """Return React for kiosk routes such as /badge and /dashboard."""
    index = FRONTEND_DIST / "index.html"
    if index.exists():
        return FileResponse(index)
    raise HTTPException(404, "Frontend build not found")
