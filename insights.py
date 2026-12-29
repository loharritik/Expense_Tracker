import datetime as dt
from fastapi import APIRouter, Depends, HTTPException, Query
from database import get_db
from auth import current_user

router = APIRouter()


@router.get("/expenses/analytics", tags=["Analytics"])
def analytics(
    month: str | None = Query(
        None,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Month in YYYY-MM format (e.g., 2026-12). Defaults to the current month.",
        examples=["2026-12"],
    ),
    user_id: int = Depends(current_user),
):
    month = month or dt.date.today().strftime("%Y-%m")
    db = get_db()
    rows = db.execute(
        """SELECT category, SUM(amount) AS amount FROM expenses
           WHERE user_id=? AND substr(date,1,7)=?
           GROUP BY category ORDER BY amount DESC""",
        (user_id, month),
    ).fetchall()
    db.close()
    total = sum(r["amount"] for r in rows)
    return {
        "month": month,
        "total": total,
        "highest_category": rows[0]["category"] if rows else None,
        "categories": [
            {
                "category": r["category"],
                "amount": r["amount"],
                "percentage": round(r["amount"] * 100 / total, 2),
            }
            for r in rows
        ],
    }


@router.get("/admin/dashboard", tags=["Admin"])
def dashboard(user_id: int = Depends(current_user)):
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id=?", (user_id,)).fetchone()
    if not user or user["role"] != "admin":
        db.close()
        raise HTTPException(403, "Admins only")
    users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    expenses = db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    db.close()
    return {"total_users": users, "total_expenses": expenses}
