from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import create_engine, Column, String
from sqlalchemy.orm import declarative_base, sessionmaker

import random
import string

app = FastAPI()

# ====================================
# CORS
# ====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ====================================
# DATABASE
# ====================================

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

# ====================================
# HELPERS
# ====================================

def generate_id(length=6):

    chars = string.ascii_letters + string.digits

    return ''.join(
        random.choice(chars)
        for _ in range(length)
    )

# ====================================
# POST /shorten
# ====================================

@app.post("/shorten")
async def shorten(data: dict):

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

    return {
        "short_url": f"http://54.166.242.32/{short_id}"
    }

# ====================================
# GET /{id}
# ====================================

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