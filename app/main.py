
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.telemetry import setup_api_telemetry, shutdown_telemetry
from app.uptime import calculate_uptime
from app.websites import router as websites_router


logger = logging.getLogger(__name__)

templates = Jinja2Templates(directory="app/templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    logger.info("PlusWatch API started")

    try:
        yield
    finally:
        logger.info("PlusWatch API stopping")
        shutdown_telemetry()


app = FastAPI(
    title="PlusWatch",
    description="Website Monitoring and Uptime Tracking System",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure Traces, Metrics and Logs.
setup_api_telemetry(app)

app.include_router(websites_router)


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    websites = db.query(models.Website).all()
    dashboard_data = []

    for website in websites:
        latest_check = (
            db.query(models.WebsiteCheck)
            .filter(models.WebsiteCheck.website_id == website.id)
            .order_by(models.WebsiteCheck.id.desc())
            .first()
        )

        uptime = calculate_uptime(db, website.id)

        dashboard_data.append(
            {
                "website": website,
                "latest_check": latest_check,
                "uptime": uptime,
            }
        )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"dashboard_data": dashboard_data},
    )


@app.get("/website/{website_id}", response_class=HTMLResponse)
def website_details(
    website_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    website = (
        db.query(models.Website)
        .filter(models.Website.id == website_id)
        .first()
    )

    if not website:
        raise HTTPException(
            status_code=404,
            detail="Website not found",
        )

    checks = (
        db.query(models.WebsiteCheck)
        .filter(models.WebsiteCheck.website_id == website_id)
        .order_by(models.WebsiteCheck.id.desc())
        .limit(50)
        .all()
    )

    latest_check = checks[0] if checks else None
    uptime = calculate_uptime(db, website_id)

    return templates.TemplateResponse(
        request=request,
        name="website.html",
        context={
            "website": website,
            "checks": checks,
            "latest_check": latest_check,
            "uptime": uptime,
        },
    )


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "PlusWatch",
    }
