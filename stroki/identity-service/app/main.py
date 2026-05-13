from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.orm import Session
from app.models import User
from app.database import SessionLocal, Base, engine
from app.schemas import *
from app.auth import *
from app.security import *

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Identity Service")


def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()


@app.get("/health")
def health():

    return {"status": "ok"}


@app.post("/api/auth/register")

def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db)
):

    return create_user(
        db,
        payload.email,
        payload.password
    )


@app.post("/api/auth/login")
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == payload.email
    ).first()

    if not user:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    if not verify_password(
        payload.password,
        user.password_hash
    ):
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )