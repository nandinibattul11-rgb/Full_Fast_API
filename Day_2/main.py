from fastapi import FastAPI
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI()

@app.get("/")
def greet():
    return {
        "message": "Welcome to FastAPI"
    }


class Student(BaseModel):
    name: str
    email: str
    course: str


client = MongoClient("mongodb://localhost:27017/")

db = client["student_db"]

students_collection = db["students"]


@app.get("/health")
def health():
    try:
        client.admin.command("ping")

        return {
            "message": "MongoDB Connected Successfully"
        }

    except Exception as e:
        return {
            "message": "MongoDB Connection Failed",
            "error": str(e)
        }


@app.post("/students")
def student_info(students: Student):

    query = students_collection.insert_one(students.model_dump())

    return {
        "message": "Student data inserted Successfully"
    }


def formatStudent(students):
    return {
        "id": str(students["_id"]),
        "name": students["name"],
        "email": students["email"],
        "course": students["course"]
    }


@app.get("/students")
def get_info():

    query = students_collection.find()

    result = []

    for students in query:
        result.append(formatStudent(students))

    return result

@app.put("/students/{student_id}")
def update_student(student_id: str, student: Student):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student_data = student.model_dump()

    result = students_collection.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": student_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student details updated successfully"
    }
    
@app.delete("/students/{student_id}")
def delete_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = students_collection.delete_one({
        "_id": ObjectId(student_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully"
    }    