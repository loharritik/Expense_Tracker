import datetime as dt
from fastapi import APIRouter, Depends, HTTPException, Query
from database import get_db
from auth import current_user

router = APIRouter(tags=["Reports"])


@router.get("/expenses/total")
def total(user_id: int = Depends(current_user)):
    db = get_db()
    row = db.execute(
        "SELECT COALESCE(SUM(amount),0) AS total FROM expenses WHERE user_id=?",
        (user_id,),
    ).fetchone()
    db.close()
    return {"total": row["total"]}


@router.get("/expenses/history")
def history(
    from_date: dt.date | None = Query(
        None,
        description="Start date in YYYY-MM-DD format (e.g., 2026-12-01).",
        examples=["2026-12-01"],
    ),
    to_date: dt.date | None = Query(
        None,
        description="End date in YYYY-MM-DD format (e.g., 2026-12-29).",
        examples=["2026-12-29"],
    ),
    user_id: int = Depends(current_user),
):
    if from_date and to_date and from_date > to_date:
        raise HTTPException(400, "from_date cannot be after to_date.")
    sql = "SELECT id,name,amount,category,date FROM expenses WHERE user_id=?"
    values = [user_id]
    if from_date:
        sql += " AND date>=?"
        values.append(from_date.isoformat())
    if to_date:
        sql += " AND date<=?"
        values.append(to_date.isoformat())
    db = get_db()
    rows = db.execute(sql + " ORDER BY date DESC", values).fetchall()
    db.close()
    return [dict(r) for r in rows]
