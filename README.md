# HCP CRM App

This project is a lightweight AI-first CRM prototype for HCP interactions. It includes:

- A React + Redux frontend with a structured form and a conversational assistant mode
- A FastAPI backend that stores interaction logs in a local SQLite database
- A sales-oriented agent workflow with tool suggestions such as follow-up scheduling, call logging, next-step recommendation, summary drafting, and opportunity updates

## Run locally

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Notes

- The frontend expects the backend at http://localhost:8000
- The app uses a local SQLite database file in the backend folder
