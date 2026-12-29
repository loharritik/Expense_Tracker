import datetime as dt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from database import get_db, Category
from auth import current_user

router = APIRouter(tags=["Expenses"])


class Expense(BaseModel):
    name: str = Field(min_length=1, description="Expense title (cannot be empty).")
    amount: float = Field(gt=0, description="Amount spent (must be greater than 0).")
    category: Category = Field(description="Food, Travel, Shopping, Education, or Entertainment.")
    date: dt.date = Field(description="Expense date in YYYY-MM-DD format (e.g., 2026-12-29).")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Expense name cannot be empty or spaces only.")
        return v


@router.post("/expenses")
def add_expense(e: Expense, user_id: int = Depends(current_user)):
    db = get_db()
    cur = db.execute(
        "INSERT INTO expenses(user_id,name,amount,category,date) VALUES(?,?,?,?,?)",
        (user_id, e.name, e.amount, e.category, e.date.isoformat()),
    )
    db.commit()
    db.close()
    return {"message": "Expense added", "id": cur.lastrowid}


@router.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, user_id: int = Depends(current_user)):
    db = get_db()
    cur = db.execute(
        "DELETE FROM expenses WHERE id=? AND user_id=?",
        (expense_id, user_id),
    )
    db.commit()
    db.close()
    if cur.rowcount == 0:
        raise HTTPException(404, "Expense not found")
    return {"message": "Expense deleted"}
