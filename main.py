from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class createCourse(BaseModel):
    code: str | None
    name: str | None
    duration: int | None = Field(default=None, gt=0)
    fee: float | None = Field(default=None, ge=0)

class updateCourse(BaseModel):
    code: str | None
    name: str | None
    duration: int | None = Field(default=None, gt=0)
    fee: float | None = Field(default=None, ge=0)

@app.get("/courses")
def get_course(
    keyword: str | None = None,
    min_fee: float | None = None,
    max_fee: float | None = None
):
    result = courses

    if keyword:
        keyword = keyword.lower()
        result = [
            courses_item for courses_item in result
            if keyword in courses_item["name"].lower()
            or keyword in courses_item["code"].lower()
        ]

    if min_fee is not None:
        result = [
            courses_item for courses_item in result
            if courses_item["fee"] >= min_fee
        ]

    if max_fee is not None:
        result = [
            courses_item for courses_item in result
            if courses_item["fee"] <= max_fee
        ]

    return result

@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    for course_item in courses:
        if (course_item["id"] == course_id):
            return course_item
        
    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )

@app.post("/courses")
def create_course(course: createCourse):
    course_id = max([course_item["id"] for course_item in courses], default=0) + 1

    if (course.code is None or course.code.strip() == ""):
        raise HTTPException(
            status_code=400,
            detail="Course code cannot be empty"
        )

    for course_item in courses:
        if (course_item["code"] == course.code):
            raise HTTPException(
                status_code=400,
                detail="Duplicate code"
            )
        
    if (course.name is None or course.name.strip() == ""):
        raise HTTPException(
            status_code=400,
            detail="Product name cannot be empty"
        )
    
    new_course = {
        "id": course_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    
    courses.append(new_course)

    return {
        "message": "Successfully added a course.",
        "data": new_course
    }

@app.put("/courses/{course_id}")
def update_course(course_id: int, update_course: updateCourse):
    if (update_course.name is None or update_course.name.strip() == ""):
        raise HTTPException(
            status_code=400,
            detail="Course name cannot be empty"
        )

    for course_item in courses:
        if (
            course_item["code"] == update_course.code
            and course_item["id"] != course_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Duplicate code"
            )
    
    for index, course_item in enumerate(courses):
        if (course_item["id"] == course_id):
            update_data = update_course.model_dump()

            courses[index].update(update_data)

            return {
                "message": "Update successful",
                "data": courses[index]
            }

    raise HTTPException (
        status_code=404,
        detail="Courses not found"
    )

@app.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: int):
    for index, course_item in enumerate(courses):
        if (course_item["id"] == course_id):
            courses.pop(index)
            return
        
    raise HTTPException(
        status_code=404,
        detail="Courses not found"
    )