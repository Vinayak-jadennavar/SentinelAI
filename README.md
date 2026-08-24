
# SentinelAI

SentinelAI is a complete AI-powered IT Incident Detection Dashboard built with:

- Frontend: HTML, CSS, JavaScript
- Backend: Python FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Incident analysis: built-in rule-based AI analysis

## Project structure

```text
SentinelAI/
├── backend/
│   ├── __init__.py
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── logs/
│   └── incident_report.txt
├── .env.example
├── requirements.txt
└── README.md
```

## 1. Create the PostgreSQL database

Open PostgreSQL / pgAdmin and create:

```sql
CREATE DATABASE sentinelai;
```

The application creates the `incidents` table automatically.

## 2. Configure the database

Copy:

```text
.env.example
```

to:

```text
.env
```

Then edit `.env`.

Example:

```text
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/sentinelai
```

Replace `YOUR_PASSWORD` with your PostgreSQL password.

## 3. Install Python packages

Open VS Code terminal in the SentinelAI project folder:

```powershell
python -m pip install -r requirements.txt
```

## 4. Start the backend

Run:

```powershell
python backend/main.py
```

You should see Uvicorn running on:

```text
http://127.0.0.1:8000
```

IMPORTANT:
Do not close this terminal while using the dashboard.

## 5. Start the frontend

In VS Code:

1. Open `frontend/index.html`.
2. Right-click it.
3. Select `Open with Live Server`.

The browser should open something similar to:

```text
http://127.0.0.1:5500/frontend/index.html
```

## 6. Dashboard

The dashboard provides:

- Backend status
- PostgreSQL status
- Severity distribution
- Incident activity
- Incident search
- Severity filtering
- Incident details
- Recommended action
- AI analysis
- Possible cause
- Risk level
- Refresh
- Analyze Logs

## Important

The backend must be running before opening/refreshing the dashboard.

Correct terminal command:

```powershell
python backend/main.py
```

If the terminal immediately returns to:

```text
PS C:\...\SentinelAI>
```

the server is not running. Check the terminal for the Python error.

## Database

The first startup automatically inserts five sample incidents if the database is empty:

- 3 HIGH
- 2 MEDIUM
- 0 LOW

This is why the dashboard initially shows those counts.
