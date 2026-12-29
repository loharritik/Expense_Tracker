from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from database import create_tables
import users, expenses, manage, reports, insights

create_tables()
app = FastAPI(title="Personal Expense Tracker")

ALLOWED_CATEGORIES = "Food, Travel, Shopping, Education, Entertainment"


def _format_validation_error(err: dict) -> dict:
    loc = [str(part) for part in err.get("loc", []) if part not in ("body", "query", "path")]
    field = loc[-1] if loc else "request"
    label = field.replace("_", " ").capitalize()
    err_type = err.get("type", "")
    raw_msg = err.get("msg", "Invalid value")
    ctx = err.get("ctx") or {}

    if err_type == "json_invalid":
        message = "Invalid JSON format in the request body."
    elif err_type == "missing":
        message = f"{label} is required."
    elif field == "month" and err_type == "string_pattern_mismatch":
        message = "Invalid month format. Use YYYY-MM (for example, 2026-12)."
    elif err_type == "literal_error" and field == "category":
        message = f"Invalid category. Choose one of: {ALLOWED_CATEGORIES}."
    elif err_type in ("date_from_datetime_parsing", "date_parsing"):
        message = f"Invalid {field.replace('_', ' ')} format. Use YYYY-MM-DD (for example, 2026-12-29)."
    elif field == "email" and err_type == "value_error":
        message = "Please enter a valid email address (for example, user@example.com)."
    elif err_type == "string_too_short":
        min_len = ctx.get("min_length", 1)
        if min_len == 1:
            message = f"{label} cannot be empty."
        else:
            message = f"{label} must be at least {min_len} characters long."
    elif err_type == "string_too_long":
        max_len = ctx.get("max_length")
        message = f"{label} must be at most {max_len} characters long."
    elif err_type == "greater_than":
        gt = ctx.get("gt", 0)
        if isinstance(gt, float) and gt.is_integer():
            gt = int(gt)
        message = f"{label} must be greater than {gt}."
    elif err_type == "int_parsing":
        if field == "expense_id":
            message = "Expense ID must be a valid whole number."
        else:
            message = f"{label} must be a valid whole number."
    elif err_type == "float_parsing":
        message = f"{label} must be a valid number."
    elif err_type == "value_error":
        message = raw_msg.removeprefix("Value error, ").strip()
    elif err_type == "string_pattern_mismatch":
        message = f"{label} has an invalid format."
    else:
        message = raw_msg

    return {"field": field, "message": message}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = [_format_validation_error(err) for err in exc.errors()]
    summary = details[0]["message"] if len(details) == 1 else "Please fix the highlighted input fields."
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation failed",
            "message": summary,
            "details": details,
        },
    )


for module in (users, expenses, manage, reports, insights):
    app.include_router(module.router)
