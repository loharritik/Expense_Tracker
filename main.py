from fastapi import FastAPI
from database import create_tables
import users, expenses, manage, reports, insights

create_tables()
app = FastAPI(title="Personal Expense Tracker")

for module in (users, expenses, manage, reports, insights):
    app.include_router(module.router)
