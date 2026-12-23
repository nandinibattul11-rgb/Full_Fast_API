from fastapi import FastAPI
import mysql.connector
from pydantic import BaseModel
app = FastAPI()

@app.get("/")
def greet():
    return {"message":"Welcome to Fast API"}

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Your Password",
        database="student_db"
    )
    return connection
    
@app.get("/health")
def health():
    # return {"message":"Your Server is Healthy"}
    #def check_database():
    try:
        connection = get_db_connection()
        if connection.is_connected():
            connection.close()
              
            return {
                    "status":"success",
                    "message": "MySQL connected Successfully"
                }
    except mysql.connector.Error as error:
            return {
                "status":"error",
                "message": str(error)
            }

class Student(BaseModel):
    name: str
    email: str
    course: str

#Creating  
@app.post('/students',status_code = 201)
def create_student(student: Student):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """ insert into students(name,email,course) values
            (%s,%s,%s)"""
            
    values = (
        student.name,
        student.email,
        student.course
    )
    
    cursor.execute(query,values)
    connection.commit()
    
    student_id = cursor.lastrowid
    cursor.close()
    connection.close()
    
    return {
        "message":"Student created Successfully",
        "student_id": student_id
    }
    
#Reading
@app.get('/students')
def get_students():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary = True)
    
    query = """select * from students"""
   
    cursor.execute(query)
    students = cursor.fetchall()
    cursor.close()
    connection.close()
    
    return {
        "students":students
    }
    
#To Read Specific Data
@app.get('/students/{student_id}')
def get_student(student_id: int):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary = True)
    
    query = """select * from students where id = %s"""
   
    cursor.execute(query,(student_id,))
    student = cursor.fetchone()
    cursor.close()
    connection.close()
    
    if student is None:
        raise HTTPException(
            status_code = 404,
            detail = "Student Not Found"
        )
    
    return student

@app.put("/students/{student_id}")
def update_student(student_id: int,student: Student):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary = True)
        
    query = """update students set name = %s,email=%s,course=%s
    where id = %s"""
    
    values = (
            student.name,
            student.email,
            student.course,
            student_id
        )
    cursor.execute(query,values)
    connection.commit()
        
    rows = cursor.rowcount
    cursor.close()
    connection.close()
    
    if rows == 0:
        raise HTTPException (
            status_code = 404,
            detail = "Student Not Found"
            )
        
    return {
        "message":"Student Updated Successfully"
    }

#To Update Spefic Field
class UpdateStudent(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None
    
@app.patch('/students/{student_id}')
def update_specific(student_id: int,student: UpdateStudent):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    cursor.execute(
        "select * from students where id = %s",(student_id,)
    )
    existing_student = cursor.fetchone()
    
    if existing_student is None:
        raise HTTPException (
            status_code = 404,
            detail = "Student Not Found"
        )
        
    if student.name is not None:
        cursor.execute(
            "Update students set name = %s where id = %s",
            (student.name,student_id)
        )
        
    if student.email is not None:
        cursor.execute(
            "Update students set eamil = %s where id = %s",
            (student.email,student_id)
        )
        
    if student.course is not None:
        cursor.execute(
        "Update students set course = %s where id = %s",
        (student.course,student_id)
    )
        
    connection.commit()
    cursor.close()
    
    return {
        "message":"Student Details Updated Successfully"
    }

#Deleting        
@app.delete('/students/{student_id}')
def stud_del(student_id: int):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """delete from students where id = %s"""
    
    cursor.execute(query,(student_id,))
    
    del_rows = cursor.rowcount
    
    cursor.close()
    connection.close()
    
    if del_rows == 0:
        raise HTTPException (
            status_code = 404,
            detail = "Student Not Found"
        )
        
    return {
        "message":"Student Deleted Successfully"
    }

    
    
    