import sqlite3
import bcrypt
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field
from database import get_db
from auth import create_token

router = APIRouter(tags=["Auth"])


class Register(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    contact: str | None = None


class Login(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
def register(u: Register):
    hashed = bcrypt.hashpw(u.password.encode(), bcrypt.gensalt()).decode()
    db = get_db()
    try:
        db.execute(
            "INSERT INTO users(name,email,password,contact) VALUES(?,?,?,?)",
            (u.name, u.email, hashed, u.contact),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Email already registered")
    finally:
        db.close()
    return {"message": "Registered"}


@router.post("/login")
def login(u: Login):
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE email=?", (u.email,)).fetchone()
    db.close()
    if not row or not bcrypt.checkpw(u.password.encode(), row["password"].encode()):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": create_token(row["id"])}
