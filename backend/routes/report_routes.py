from fastapi import APIRouter, HTTPException, File, UploadFile
from fastapi.responses import FileResponse
from typing import Optional
import os
import uuid
from datetime import datetime
import logging

from models import FraudReportSubmission, FraudReportResponse, FraudReportMetadata, ErrorResponse
from database import db_manager
from services.report_generator import ReportGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/report", tags=["reports"])
report_gen = ReportGenerator()

def generate_case_id() -> str:
    """Generate a unique case ID"""
    timestamp = datetime.now().strftime("%Y%m%d")
    unique_id = str(uuid.uuid4())[:8].upper()
    return f"CASE{timestamp}{unique_id}"

@router.post("/submit", response_model=FraudReportResponse)
async def submit_fraud_report(report: FraudReportSubmission):
    """Submit a fraud report and generate PDF/Word documents"""
    try:
        # Generate unique case ID
        case_id = generate_case_id()
        
        # Generate AI risk score
        ai_risk_score = report_gen.generate_ai_risk_score(report.scam_type, report.description)
        
        # Prepare report data for storage
        report_data = {
            "case_id": case_id,
            "name": report.name,
            "email": report.email,
            "scam_type": report.scam_type,
            "description": report.description,
            "evidence_path": report.evidence_path,
            "date_reported": report.date or datetime.now().strftime("%Y-%m-%d"),
            "location": report.location,
            "amount_lost": report.amount_lost,
            "fraudster_contact": report.fraudster_contact,
            "ai_risk_score": ai_risk_score,
            "status": "submitted",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # Store in database
        db_manager.insert_report(report_data)
        
        # Generate PDF and Word reports
        generated_reports = report_gen.generate_reports(report_data)
        
        return FraudReportResponse(
            message="Report submitted successfully",
            case_id=case_id,
            pdf_report=f"/report/download/pdf/{case_id}",
            docx_report=f"/report/download/docx/{case_id}",
            ai_risk_score=ai_risk_score
        )
        
    except Exception as e:
        logger.error(f"Error submitting fraud report: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/{case_id}", response_model=FraudReportMetadata)
async def get_fraud_report(case_id: str):
    """Retrieve fraud report metadata by case ID"""
    try:
        report = db_manager.get_report_by_case_id(case_id)
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return FraudReportMetadata(**report)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving fraud report {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/download/pdf/{case_id}")
async def download_pdf_report(case_id: str):
    """Download fraud report as PDF"""
    try:
        # Check if report exists in database
        report = db_manager.get_report_by_case_id(case_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Check if PDF file exists
        pdf_filename = f"fraud_report_{case_id}.pdf"
        pdf_path = os.path.join(report_gen.reports_dir, pdf_filename)
        
        if not os.path.exists(pdf_path):
            # Regenerate the report if file doesn't exist
            logger.info(f"PDF not found for {case_id}, regenerating...")
            report_gen.generate_pdf_report(report)
        
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="PDF report file not found")
        
        return FileResponse(
            path=pdf_path,
            filename=pdf_filename,
            media_type="application/pdf"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading PDF report {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/download/docx/{case_id}")
async def download_docx_report(case_id: str):
    """Download fraud report as Word document"""
    try:
        # Check if report exists in database
        report = db_manager.get_report_by_case_id(case_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Check if Word file exists
        docx_filename = f"fraud_report_{case_id}.docx"
        docx_path = os.path.join(report_gen.reports_dir, docx_filename)
        
        if not os.path.exists(docx_path):
            # Regenerate the report if file doesn't exist
            logger.info(f"Word document not found for {case_id}, regenerating...")
            report_gen.generate_docx_report(report)
        
        if not os.path.exists(docx_path):
            raise HTTPException(status_code=404, detail="Word document not found")
        
        return FileResponse(
            path=docx_path,
            filename=docx_filename,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading Word report {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/all")
async def get_all_reports():
    """Retrieve all fraud reports (for admin purposes)"""
    try:
        reports = db_manager.get_all_reports()
        return {"reports": reports, "total": len(reports)}
        
    except Exception as e:
        logger.error(f"Error retrieving all reports: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.put("/{case_id}/status")
async def update_report_status(case_id: str, status: str):
    """Update the status of a fraud report"""
    try:
        valid_statuses = ["submitted", "under_investigation", "resolved", "closed"]
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
        
        success = db_manager.update_report_status(case_id, status)
        
        if not success:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return {"message": f"Report {case_id} status updated to {status}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating report status {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/upload-evidence")
async def upload_evidence(file: UploadFile = File(...)):
    """Upload evidence file for a fraud report"""
    try:
        # Create uploads directory if it doesn't exist
        uploads_dir = "uploads"
        os.makedirs(uploads_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(uploads_dir, unique_filename)
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        return {
            "message": "Evidence uploaded successfully",
            "file_path": file_path,
            "original_filename": file.filename
        }
        
    except Exception as e:
        logger.error(f"Error uploading evidence file: {e}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
