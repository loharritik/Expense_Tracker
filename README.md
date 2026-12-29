# Personal Expense Tracker

A team-built REST API for tracking personal expenses, built with **FastAPI**, **SQLite**, **bcrypt**, and **JWT** authentication.

## Features & Team Ownership

| No. | Feature | Route | File | Member | Branch | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User registration | `POST /register` | `users.py` | Ritek | `ritek` | Done |
| 2 | User login | `POST /login` | `users.py` | Ritek | `ritek` | Done |
| 3 | Add daily expenses | `POST /expenses` | `expenses.py` | Prabhavati | `prabhavati` | Done |
| 4 | View all expenses | `GET /expenses` | `manage.py` | Sidhhart | `sidhhart` | Done |
| 4 | Filter by category | `GET /expenses?category=Food` | `manage.py` | Sidhhart | `sidhhart` | Done |
| 4 | Update an expense | `PUT /expenses/{expense_id}` | `manage.py` | Sidhhart | `sidhhart` | Done |
| 5 | Delete an expense | `DELETE /expenses/{expense_id}` | `expenses.py` | Prabhavati | `prabhavati` | Done |
| 6 | Total expenses | `GET /expenses/total` | `reports.py` | Safiya | `safiya` | Done |
| 7 | Expense history | `GET /expenses/history` | `reports.py` | Safiya | `safiya` | Done |
| 8 | Expense analytics | `GET /expenses/analytics` | `insights.py` | Krunal | `krunal` | Done |
| 9 | Admin dashboard | `GET /admin/dashboard` | `insights.py` | Krunal | `krunal` | Done |

Allowed expense categories: `Food`, `Travel`, `Shopping`, `Education`, `Entertainment`.

## Project Structure

```text
.
├── auth.py            # JWT token creation and Bearer auth dependency
├── database.py        # SQLite connection (expenses.db) and table setup
├── expenses.py        # Prabhavati's routes: POST /expenses, DELETE /expenses/{id}
├── insights.py        # Krunal's routes: GET /expenses/analytics, GET /admin/dashboard
├── main.py            # FastAPI app entry point (registers all routers)
├── manage.py          # Sidhhart's routes: GET /expenses, PUT /expenses/{id}
├── reports.py         # Safiya's routes: GET /expenses/total, GET /expenses/history
├── requirements.txt   # Python dependencies
├── users.py           # Ritek's routes: POST /register, POST /login (Auth tag)
├── .gitignore         # Ignores .venv/, __pycache__/, and expenses.db
└── README.md
```

## Setup & Run Locally

**Requirements:** Python 3.10+ and Git.

```bash
git clone https://github.com/loharritik/Expense_Tracker.git
cd Expense_Tracker
```

1. **Create a virtual environment and install dependencies**
   - In **VS Code**: press `Ctrl+Shift+P` → **Python: Create Environment** → **Venv** → select `requirements.txt`, then open a new terminal.
   - Or via terminal (Windows PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     pip install -r requirements.txt
     ```

2. **Start the server**
   ```bash
   python -m uvicorn main:app --reload
   ```
   Wait for `Application startup complete.` (SQLite creates `expenses.db` automatically on startup).

3. **Open Swagger UI**
   Visit **http://127.0.0.1:8000/docs**

   *(Note: `GET /` returns `404` because all routes are documented and tested at `/docs`.)*

## Testing Auth APIs

### `POST /register`
```json
{
  "name": "Test",
  "email": "test@example.com",
  "password": "test1234",
  "contact": "9876543210"
}
```
- `name` (required, min length 1), `email` (required, valid & unique), `password` (required, 8–64 chars, bcrypt-hashed), `contact` (optional).
- Response (`200`): `{"message": "Registered"}`
- Duplicate email returns `400 "Email already registered"`.
- New users always receive the `user` role (`admin` cannot be set during registration).

### `POST /login`
```json
{
  "email": "test@example.com",
  "password": "test1234"
}
```
- Response (`200`): `{"access_token": "<jwt>"}` (HS256, expires in 2 hours).
- Wrong credentials return `401 "Wrong email or password"`.
- In Swagger UI, click **Authorize** and paste the `access_token` to test protected routes.

## Team Git Workflow

1. Create your own branch (`git checkout -b <yourname>`) and edit only your assigned file.
2. Sync with `main`:
   ```bash
   git pull --no-rebase origin main
   ```
3. Commit and push your work:
   ```bash
   git add <yourfile.py>
   git commit -m "Add my routes"
   git push -u origin <yourname>
   ```
4. Open a Pull Request into `main` on GitHub.

## Notes

- **Security:** `auth.py` loads `JWT_SECRET` from the environment; if unset, it generates and stores a random key locally in `.jwt_secret` (git-ignored) so no secret is committed to GitHub.
- **Local database:** `expenses.db` is git-ignored. Delete it locally if you want a fresh database reset.
