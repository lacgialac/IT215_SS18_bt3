from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter()

VALID_ENROLLMENT_STATUSES = ["STUDYING", "COMPLETED"]


@router.get("/courses/{course_id}/students", response_model=schemas.CourseStudentsResponse)
def get_course_students(course_id: int, db: Session = Depends(get_db)):
    # 1. Khóa học phải tồn tại -> 404
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Khóa học không tồn tại")

    # 2. JOIN Student + Enrollment, lọc điều kiện, loại trùng, sort theo tên
    students = (
        db.query(models.Student)
        .join(models.Enrollment, models.Enrollment.student_id == models.Student.id)
        .filter(
            models.Enrollment.course_id == course_id,
            models.Enrollment.status.in_(VALID_ENROLLMENT_STATUSES),
            models.Student.status == "ACTIVE",
        )
        .distinct()
        .order_by(models.Student.full_name.asc())
        .all()
    )

    # 3. Khóa học tồn tại nhưng chưa/không có sinh viên -> vẫn trả 200, list rỗng
    return schemas.CourseStudentsResponse(
        course_id=course.id,
        course_name=course.name,
        total_students=len(students),
        students=students,
    )