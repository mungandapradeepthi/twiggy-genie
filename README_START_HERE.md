# Twiggy Genie — Phase 1 starter

## Backend setup (Windows PowerShell)

1. Install Python 3.12 and PostgreSQL. Create a database named `twiggy_db`.
2. Open a terminal in `backend` and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

3. Edit `.env` and replace `CHANGE_ME` with your PostgreSQL password. If your password contains URL-special characters, URL-encode them.
4. Put the extracted dataset's restaurant and dish JSON/CSV files into `backend/dataset/`.
5. Start the API:

```powershell
uvicorn app.main:app --reload
```

6. Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.
7. In a second terminal (with the virtual environment activated), import the dataset:

```powershell
python scripts/seed_data.py
```

The importer handles common flat JSON arrays and CSV columns. The exact dataset README should be checked before treating the import count as authoritative; adjust field aliases if the supplied files use different names. Do not commit `.env` or API keys.
