from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy import create_engine, Column, String
from sqlalchemy.orm import declarative_base, sessionmaker

import random
import string

app = FastAPI()

templates = Jinja2Templates(directory="templates")

# =========================
# DATABASE
# =========================

DATABASE_URL = "sqlite:///./shortener.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


class URL(Base):
    __tablename__ = "urls"

    id = Column(String, primary_key=True, index=True)
    original_url = Column(String, nullable=False)


Base.metadata.create_all(bind=engine)

# =========================
# HELPERS
# =========================

def generate_id(length=6):

    chars = string.ascii_letters + string.digits

    return ''.join(
        random.choice(chars)
        for _ in range(length)
    )


# =========================
# HOME
# =========================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# =========================
# CREATE SHORT URL
# =========================

@app.post("/shorten")
async def shorten(data: dict, request: Request):

    url = data.get("url")

    if not url:

        raise HTTPException(
            status_code=400,
            detail="URL requerida"
        )

    db = SessionLocal()

    short_id = generate_id()

    new_url = URL(
        id=short_id,
        original_url=url
    )

    db.add(new_url)

    db.commit()

    base_url = str(request.base_url)

    return {
        "short_url": f"{base_url}{short_id}"
    }


# =========================
# REDIRECT
# =========================

@app.get("/{short_id}")
async def redirect(short_id: str):

    db = SessionLocal()

    url = db.query(URL).filter(
        URL.id == short_id
    ).first()

    if not url:

        raise HTTPException(
            status_code=404,
            detail="URL no encontrada"
        )

    return RedirectResponse(
        url=url.original_url
    )