# Student Grade App

A FastAPI backend and Streamlit frontend for recording student marks and viewing
their calculated grades.

## Setup

From the project directory, create and activate a virtual environment, then
install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

Open two terminals in the project directory. Start the API in the first:

```powershell
uvicorn backend:app --reload
```

Start the Streamlit app in the second:

```powershell
streamlit run frontend.py
```

The app creates `grades.db` locally when the backend starts. The database is
ignored by Git so student records are not published with the source code.
