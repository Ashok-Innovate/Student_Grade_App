from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3
from typing import List

app = FastAPI(title="Student Grade Manager API")

DB_NAME = "grades.db"


# Initialize SQLite Database
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mark REAL NOT NULL,
            grade TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


# Grade Calculation Logic
def calculate_grade(mark: float) -> str:
    if 91 <= mark <= 100:
        return "A+"
    elif 81 <= mark < 91:
        return "A"
    elif 76 <= mark < 81:
        return "B+"
    elif 71 <= mark < 76:
        return "B"
    elif 51 <= mark < 71:
        return "C"
    else:
        return "D"  # Covers 0 to 50


# Pydantic Models
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Student Name")
    mark: float = Field(..., ge=0, le=100, description="Mark between 0 and 100")


class StudentResponse(BaseModel):
    id: int
    name: str
    mark: float
    grade: str


# API Endpoints
@app.post("/students/", response_model=StudentResponse)
def add_student(student: StudentCreate):
    grade = calculate_grade(student.mark)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, mark, grade) VALUES (?, ?, ?)",
        (student.name.strip(), student.mark, grade),
    )
    student_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return StudentResponse(
        id=student_id, name=student.name.strip(), mark=student.mark, grade=grade
    )


@app.get("/students/", response_model=List[StudentResponse])
def get_students():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, mark, grade FROM students ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [
        StudentResponse(id=r[0], name=r[1], mark=r[2], grade=r[3]) for r in rows
    ]


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Student not found")
    conn.commit()
    conn.close()
    return {"message": "Student deleted successfully"}