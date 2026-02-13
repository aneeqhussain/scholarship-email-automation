"""
Scholarship Email Automation - FastAPI Backend
Complete API for generating and sending personalized scholarship emails
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
import shutil
import os
import pandas as pd
from typing import List, Optional
import logging
import sys

# Add llm_workspace to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'llm_workspace'))

from llm_workspace.email_generator import get_email_generator
from email_service import send_email, validate_email_credentials

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Scholarship Email Automation API",
    description="AI-powered scholarship email generation and sending system",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup Directories
UPLOAD_DIR = "uploads"
PROFESSOR_CSV = "all_professors.csv"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize email generator
email_generator = None

@app.on_event("startup")
async def startup_event():
    """Initialize the email generator on startup"""
    global email_generator
    try:
        email_generator = get_email_generator("llm_workspace/scholarship-email-assistant-fast")
        logger.info("Email generator initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize email generator: {e}")
        logger.warning("Will use template-based generation")


# --- MODELS ---

class UserProfile(BaseModel):
    name: str
    email: EmailStr
    cgpa: str
    field: str
    graduation_year: str
    university: str
    projects: str


class EmailGenerationRequest(BaseModel):
    user_profile: UserProfile
    professor_name: str
    professor_email: EmailStr
    professor_university: str
    professor_department: str
    professor_field: str


class EmailSendRequest(BaseModel):
    sender_email: EmailStr
    sender_password: str
    recipient_email: EmailStr
    subject: str
    body: str
    user_name: str  # To locate attachments
    scheduled_time: Optional[str] = None  # ISO format string


class BatchEmailRequest(BaseModel):
    sender_email: EmailStr
    sender_password: str
    recipients: List[dict]  # List of {email: str, name: str, subject: str, body: str}
    user_name: str
    scheduled_time: Optional[str] = None


class CredentialsValidationRequest(BaseModel):
    email: EmailStr
    password: str


# --- ENDPOINTS ---

@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "online",
        "version": "2.0.0",
        "message": "Scholarship Email Automation API is running",
        "model_loaded": email_generator is not None
    }


@app.get("/professors")
def get_professors(field: Optional[str] = None, limit: int = 100):
    """
    Get list of professors from CSV database
    
    Args:
        field: Filter by field (AI, Data Science, Cybersecurity)
        limit: Maximum number of results
    """
    try:
        # Check for uploaded CSV first, then default
        csv_path = "uploaded_professors.csv" if os.path.exists("uploaded_professors.csv") else PROFESSOR_CSV
        
        if not os.path.exists(csv_path):
            raise HTTPException(status_code=404, detail="Professor database not found")
        
        df = pd.read_csv(csv_path)
        
        # Filter by field if specified
        if field:
            df = df[df['field'].str.contains(field, case=False, na=False)]
        
        # Limit results
        df = df.head(limit)
        
        # Convert to list of dicts
        professors = df.to_dict('records')
        
        return {
            "total": len(professors),
            "professors": professors
        }
        
    except Exception as e:
        logger.error(f"Error fetching professors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-email")
async def generate_email(request: EmailGenerationRequest):
    """
    Generate a personalized email using the fine-tuned LLM
    
    Returns:
        Dict with 'subject' and 'body'
    """
    try:
        if email_generator is None:
            raise HTTPException(
                status_code=503,
                detail="Email generator not initialized. Model may still be training."
            )
        
        # Generate email
        result = email_generator.generate_email(
            user_name=request.user_profile.name,
            user_email=request.user_profile.email,
            user_cgpa=request.user_profile.cgpa,
            user_field=request.user_profile.field,
            user_graduation_year=request.user_profile.graduation_year,
            user_university=request.user_profile.university,
            user_projects=request.user_profile.projects,
            professor_name=request.professor_name,
            professor_university=request.professor_university,
            professor_department=request.professor_department,
            professor_field=request.professor_field
        )
        
        logger.info(f"Generated email for {request.user_profile.name} to {request.professor_name}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating email: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload-documents")
async def upload_documents(
    user_name: str = Form(...),
    cv: UploadFile = File(...),
    degree: Optional[UploadFile] = File(None),
    transcript: Optional[UploadFile] = File(None),
    proposal: Optional[UploadFile] = File(None)
):
    """
    Upload user documents (CV, degree, transcript, proposal)
    
    Returns:
        List of uploaded files
    """
    try:
        # Create user directory
        user_dir = os.path.join(UPLOAD_DIR, user_name.replace(" ", "_").lower())
        os.makedirs(user_dir, exist_ok=True)
        
        # Clear existing files
        for file in os.listdir(user_dir):
            os.remove(os.path.join(user_dir, file))
        
        saved_files = []
        
        # Save files
        for file in [cv, degree, transcript, proposal]:
            if file and file.filename:
                file_path = os.path.join(user_dir, file.filename)
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                saved_files.append(file.filename)
                logger.info(f"Saved {file.filename} for {user_name}")
        
        return {
            "status": "success",
            "user": user_name,
            "files": saved_files,
            "directory": user_dir
        }
        
    except Exception as e:
        logger.error(f"Error uploading documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validate-credentials")
async def validate_credentials(request: CredentialsValidationRequest):
    """
    Validate email credentials before sending
    
    Returns:
        Validation result
    """
    try:
        result = validate_email_credentials(request.email, request.password)
        return result
        
    except Exception as e:
        logger.error(f"Error validating credentials: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/send-email")
async def send_email_endpoint(request: EmailSendRequest):
    """
    Send email with attachments
    
    Returns:
        Send result
    """
    try:
        # Get user's uploaded files
        user_dir = os.path.join(UPLOAD_DIR, request.user_name.replace(" ", "_").lower())
        
        if not os.path.exists(user_dir):
            raise HTTPException(
                status_code=404,
                detail=f"No documents found for user {request.user_name}. Please upload documents first."
            )
        
        # Get all files in user directory
        attachments = [
            os.path.join(user_dir, f)
            for f in os.listdir(user_dir)
            if os.path.isfile(os.path.join(user_dir, f))
        ]
        
        if request.scheduled_time:
            from datetime import datetime
            import asyncio
            
            try:
                scheduled_dt = datetime.fromisoformat(request.scheduled_time.replace('Z', '+00:00'))
                now = datetime.now(scheduled_dt.tzinfo)
                delay = (scheduled_dt - now).total_seconds()
                
                if delay > 0:
                    logger.info(f"Scheduling email to {request.recipient_email} in {delay} seconds")
                    
                    async def delayed_send():
                        await asyncio.sleep(delay)
                        send_email(
                            sender_email=request.sender_email,
                            sender_password=request.sender_password,
                            recipient_email=request.recipient_email,
                            subject=request.subject,
                            body=request.body,
                            attachments=attachments
                        )
                        logger.info(f"Scheduled email sent to {request.recipient_email}")
                    
                    background_tasks.add_task(delayed_send)
                    return {"success": True, "message": f"Email scheduled for {request.scheduled_time}"}
            except Exception as e:
                logger.error(f"Error scheduling email: {e}")
                raise HTTPException(status_code=400, detail=f"Invalid scheduled time format: {e}")

        # Send email immediately if no schedule
        result = send_email(
            sender_email=request.sender_email,
            sender_password=request.sender_password,
            recipient_email=request.recipient_email,
            subject=request.subject,
            body=request.body,
            attachments=attachments
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload-csv")
async def upload_csv(csv_file: UploadFile = File(...)):
    """
    Upload custom professor CSV file
    
    Returns:
        Upload status and professor count
    """
    try:
        if not csv_file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV")
        
        # Save uploaded CSV
        csv_path = "uploaded_professors.csv"
        with open(csv_path, "wb") as buffer:
            shutil.copyfileobj(csv_file.file, buffer)
        
        # Validate CSV
        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            os.remove(csv_path)
            raise HTTPException(status_code=400, detail=f"Could not read CSV file: {e}")

        required_columns = ['name', 'email', 'university', 'field']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            os.remove(csv_path)
            raise HTTPException(
                status_code=400,
                detail=f"CSV missing required columns: {', '.join(missing_columns)}"
            )
        
        errors = []
        import re
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

        for index, row in df.iterrows():
            row_errors = []
            for col in required_columns:
                if pd.isna(row[col]) or str(row[col]).strip() == "":
                    row_errors.append(f"Missing {col}")
            
            if not pd.isna(row['email']) and not re.match(email_regex, str(row['email'])):
                row_errors.append("Invalid email format")
            
            if row_errors:
                errors.append({"row": index + 2, "errors": row_errors})

        if errors:
            os.remove(csv_path)
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": "CSV validation failed",
                    "errors": errors[:10],  # Return first 10 errors
                    "total_errors": len(errors)
                }
            )

        logger.info(f"Uploaded CSV with {len(df)} professors")
        
        return {
            "status": "success",
            "message": f"Uploaded {len(df)} professors",
            "professors_count": len(df),
            "csv_path": csv_path
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading CSV: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/training-status")
def get_training_status():
    """
    Check if model training is running or completed
    
    Returns:
        Training status information
    """
    try:
        model_path = "llm_workspace/scholarship-email-assistant-fast"
        
        # Check if model exists
        model_exists = os.path.exists(model_path) and os.path.exists(os.path.join(model_path, "config.json"))
        
        # Check if training script is running
        import psutil
        training_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = proc.info.get('cmdline', [])
                if cmdline and any('finetune' in str(cmd).lower() for cmd in cmdline):
                    training_running = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Determine status
        if model_exists:
            status = "completed"
            message = "Model training completed successfully"
        elif training_running:
            status = "training"
            message = "Model is currently training..."
        else:
            status = "not_started"
            message = "Model training not started or failed. Check llm_workspace/README_FAST.md"
        
        return {
            "status": status,
            "message": message,
            "model_exists": model_exists,
            "training_running": training_running,
            "model_path": model_path
        }
        
    except Exception as e:
        logger.error(f"Error checking training status: {e}")
        return {
            "status": "error",
            "message": str(e),
            "model_exists": False,
            "training_running": False
        }


@app.get("/stats")
def get_stats():
    """Get system statistics"""
    try:
        # Count professors
        professor_count = 0
        csv_source = "default"
        
        # Check for uploaded CSV first
        if os.path.exists("uploaded_professors.csv"):
            df = pd.read_csv("uploaded_professors.csv")
            professor_count = len(df)
            csv_source = "uploaded"
        elif os.path.exists(PROFESSOR_CSV):
            df = pd.read_csv(PROFESSOR_CSV)
            professor_count = len(df)
        
        # Count uploaded users
        user_count = 0
        if os.path.exists(UPLOAD_DIR):
            user_count = len([d for d in os.listdir(UPLOAD_DIR) if os.path.isdir(os.path.join(UPLOAD_DIR, d))])
        
        # Get training status
        training_status = get_training_status()
        
        return {
            "professors_in_database": professor_count,
            "csv_source": csv_source,
            "users_with_uploads": user_count,
            "model_status": training_status["status"],
            "model_message": training_status["message"]
        }
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return {"error": str(e)}


# Run server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
