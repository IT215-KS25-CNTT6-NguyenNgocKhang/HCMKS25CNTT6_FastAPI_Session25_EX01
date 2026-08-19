from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse


app = FastAPI()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_COURSES = {
    "Python Basic",
    "FastAPI",
    "Data Analysis",
}

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
}

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
}

MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB

@app.post("/students/register")
async def register_student(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    course: str = Form(...),
    avatar: UploadFile = File(...),
):

    full_name = full_name.strip()

    if not full_name:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Full name is required",
            },
        )

    email = email.strip()

    if (
        not email
        or "@" not in email
        or email.startswith("@")
        or email.endswith("@")
    ):
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Invalid email",
            },
        )

    phone = phone.strip()

    if not phone.isdigit() or len(phone) != 10:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Phone number must contain exactly 10 digits",
            },
        )

    course = course.strip()

    if course not in ALLOWED_COURSES:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Course is not available",
            },
        )

    if not avatar.filename:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Avatar file is required",
            },
        )

    extension = Path(avatar.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Only JPG and PNG files are allowed",
            },
        )

    if avatar.content_type not in ALLOWED_CONTENT_TYPES:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Invalid image type",
            },
        )

    content = await avatar.read()

    if len(content) > MAX_FILE_SIZE:
        return JSONResponse(
            status_code=413,
            content={
                "success": False,
                "message": "Avatar file must not exceed 2 MB",
            },
        )

    new_filename = f"{uuid4().hex}{extension}"

    file_path = UPLOAD_DIR / new_filename

    with open(file_path, "wb") as file:
        file.write(content)

    return {
        "success": True,
        "message": "Registration successful",
        "data": {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "course": course,
            "avatar": str(file_path),
        },
    }