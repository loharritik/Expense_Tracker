import datetime as dt
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from database import get_db, Category
from auth import current_user

router = APIRouter(tags=["Expenses"])


class ExpenseUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, description="New expense title.")
    amount: float | None = Field(None, gt=0, description="New amount (must be greater than 0).")
    category: Category | None = Field(None, description="Food, Travel, Shopping, Education, or Entertainment.")
    date: dt.date | None = Field(None, description="New date in YYYY-MM-DD format (e.g., 2026-12-29).")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Expense name cannot be empty or spaces only.")
        return v


@router.get("/expenses")
def view_expenses(
    category: Category | None = Query(
        None,
        description="Optional filter: Food, Travel, Shopping, Education, or Entertainment.",
    ),
    user_id: int = Depends(current_user),
):
    sql = "SELECT id,name,amount,category,date FROM expenses WHERE user_id=?"
    values = [user_id]
    if category:
        sql += " AND category=?"
        values.append(category)
    db = get_db()
    rows = db.execute(sql, values).fetchall()
    db.close()
    return [dict(r) for r in rows]


@router.put("/expenses/{expense_id}")
def update_expense(
    expense_id: int,
    e: ExpenseUpdate,
    user_id: int = Depends(current_user),
):
    fields = e.model_dump(exclude_none=True, mode="json")
    if not fields:
        raise HTTPException(400, "Nothing to update")
    changes = ", ".join(f"{key}=?" for key in fields)
    db = get_db()
    cur = db.execute(
        f"UPDATE expenses SET {changes} WHERE id=? AND user_id=?",
        [*fields.values(), expense_id, user_id],
    )
    db.commit()
    db.close()
    if cur.rowcount == 0:
        raise HTTPException(404, "Expense not found")
    return {"message": "Expense updated"}
