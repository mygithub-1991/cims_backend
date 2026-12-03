from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.auth import get_current_user
from app.routers import auth, schools, teachers, batches, students, fee_records, attendance, sync, expenses, academic_years, offers, enquiries

app = FastAPI(
    title="CIMS Backend API",
    description="Coaching Institute Management System - Backend API",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers (everything except login/bootstrap requires a valid token)
auth_required = [Depends(get_current_user)]
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(schools.router, prefix="/api/schools", dependencies=auth_required, tags=["Schools"])
app.include_router(teachers.router, prefix="/api/teachers", dependencies=auth_required, tags=["Teachers"])
app.include_router(batches.router, prefix="/api/batches", dependencies=auth_required, tags=["Batches"])
app.include_router(students.router, prefix="/api/students", dependencies=auth_required, tags=["Students"])
app.include_router(fee_records.router, prefix="/api/fee-records", dependencies=auth_required, tags=["Fee Records"])
app.include_router(attendance.router, prefix="/api/attendance", dependencies=auth_required, tags=["Attendance"])
app.include_router(academic_years.router, prefix="/api/academic-years", dependencies=auth_required, tags=["Academic Years"])
app.include_router(offers.router, prefix="/api/offers", dependencies=auth_required, tags=["Offers"])
app.include_router(enquiries.router, prefix="/api/enquiries", dependencies=auth_required, tags=["Enquiries"])
app.include_router(expenses.router)
app.include_router(sync.router, prefix="/api/sync", tags=["Sync"], dependencies=auth_required)


@app.get("/")
def read_root():
    return {
        "message": "CIMS Backend API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
