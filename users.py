import sqlite3
import bcrypt
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator
from database import get_db
from auth import create_token

router = APIRouter(tags=["Auth"])


class Register(BaseModel):
    name: str = Field(min_length=1, description="Full name (cannot be empty).")
    email: EmailStr = Field(description="Valid email address (must be unique).")
    password: str = Field(min_length=8, max_length=64, description="8 to 64 characters.")
    contact: str | None = Field(None, description="Optional phone or contact info.")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty or spaces only.")
        return v

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password is too long (maximum 72 bytes).")
        return v


class Login(BaseModel):
    email: EmailStr = Field(description="Registered email address.")
    password: str = Field(min_length=1, description="Account password.")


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
