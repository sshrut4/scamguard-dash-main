"""
Report generation routes for fraud analysis results
Generates PDF and Word reports from analysis data
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import os
import tempfile
from datetime import datetime
import json
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
import base64

# For PDF generation
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# For Word generation
try:
    from docx import Document
    from docx.shared import Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import RGBColor
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

router = APIRouter()

class AnalysisResult(BaseModel):
    analysis_type: str
    input_data: Optional[str] = None
    filename: Optional[str] = None
    result: Dict[str, Any]
    timestamp: Optional[str] = None

class ReportRequest(BaseModel):
    case_id: str
    analysis_results: List[AnalysisResult]
    user_info: Optional[Dict[str, str]] = None
    additional_notes: Optional[str] = None

def generate_case_id() -> str:
    """Generate a unique case ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"CASE{timestamp}{hash(timestamp) % 10000:04d}"

def create_risk_chart(analysis_results):
    """Create a risk level distribution chart"""
    risk_levels = {'low': 0, 'medium': 0, 'high': 0}
    
    for result in analysis_results:
        risk_level = result.result.get('risk_level', 'low').lower()
        if risk_level in risk_levels:
            risk_levels[risk_level] += 1
    
    # Create pie chart
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = list(risk_levels.keys())
    sizes = list(risk_levels.values())
    colors = ['#10B981', '#F59E0B', '#EF4444']  # Green, Yellow, Red
    
    if sum(sizes) > 0:
        ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax.set_title('Risk Level Distribution')
    else:
        ax.text(0.5, 0.5, 'No Data Available', ha='center', va='center', transform=ax.transAxes)
        ax.set_title('Risk Level Distribution')
    
    # Save to bytes
    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

def create_confidence_chart(analysis_results):
    """Create a confidence score distribution chart"""
    confidences = []
    analysis_types = []
    
    for result in analysis_results:
        confidence = result.result.get('confidence', 0)
        if isinstance(confidence, (int, float)):
            confidences.append(confidence * 100 if confidence <= 1 else confidence)
            analysis_types.append(result.analysis_type.title())
    
    if not confidences:
        # Create empty chart
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, 'No Confidence Data Available', ha='center', va='center', transform=ax.transAxes)
        ax.set_title('Confidence Scores by Analysis Type')
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
        img_buffer.seek(0)
        plt.close()
        return img_buffer
    
    # Create bar chart
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(range(len(confidences)), confidences, color=['#3B82F6', '#8B5CF6', '#F59E0B'])
    
    ax.set_xlabel('Analysis')
    ax.set_ylabel('Confidence (%)')
    ax.set_title('Confidence Scores by Analysis Type')
    ax.set_xticks(range(len(analysis_types)))
    ax.set_xticklabels(analysis_types, rotation=45, ha='right')
    ax.set_ylim(0, 100)
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{height:.1f}%', ha='center', va='bottom')
    
    plt.tight_layout()
    
    # Save to bytes
    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

def get_risk_color_hex(risk_level: str) -> str:
    """Get hex color for risk level"""
    colors_map = {
        'high': '#DC2626',    # Red
        'medium': '#D97706',  # Orange  
        'low': '#059669',     # Green
        'unknown': '#6B7280'  # Gray
    }
    return colors_map.get(risk_level.lower(), '#6B7280')

def create_pdf_report(report_data: ReportRequest, output_path: str):
    """Generate PDF report from analysis results"""
    if not PDF_AVAILABLE:
        raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")
    
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1F2937')
    )
    story.append(Paragraph("🛡️ Fraud Detection Analysis Report", title_style))
    story.append(Spacer(1, 20))
    
    # Case Information
    case_info_style = ParagraphStyle(
        'CaseInfo',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=10,
        leftIndent=20
    )
    
    story.append(Paragraph(f"<b>Case ID:</b> {report_data.case_id}", case_info_style))
    story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", case_info_style))
    story.append(Paragraph(f"<b>Total Analyses:</b> {len(report_data.analysis_results)}", case_info_style))
    story.append(Spacer(1, 20))
    
    # Add charts if we have data
    if report_data.analysis_results:
        # Risk Level Chart
        story.append(Paragraph("📊 Risk Level Distribution", styles['Heading2']))
        risk_chart = create_risk_chart(report_data.analysis_results)
        story.append(Image(risk_chart, width=5*inch, height=3*inch))
        story.append(Spacer(1, 15))
        
        # Confidence Chart  
        story.append(Paragraph("📈 Confidence Scores", styles['Heading2']))
        confidence_chart = create_confidence_chart(report_data.analysis_results)
        story.append(Image(confidence_chart, width=6*inch, height=4*inch))
        story.append(Spacer(1, 15))
    
    # User Information
    if report_data.user_info:
        story.append(Paragraph("<b>User Information:</b>", styles['Heading2']))
        for key, value in report_data.user_info.items():
            story.append(Paragraph(f"<b>{key.title()}:</b> {value}", case_info_style))
        story.append(Spacer(1, 15))
    
    # Analysis Results
    story.append(Paragraph("📊 Analysis Results", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    for i, analysis in enumerate(report_data.analysis_results, 1):
        # Analysis header
        analysis_title = f"Analysis {i}: {analysis.analysis_type.title()}"
        story.append(Paragraph(analysis_title, styles['Heading3']))
        
        # Create analysis details table
        data = [
            ['Property', 'Value'],
            ['Analysis Type', analysis.analysis_type.title()],
            ['Timestamp', analysis.timestamp or datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ]
        
        if analysis.filename:
            data.append(['File Name', analysis.filename])
        if analysis.input_data:
            # Truncate long text
            display_text = analysis.input_data[:100] + "..." if len(analysis.input_data) > 100 else analysis.input_data
            data.append(['Input Text', display_text])
        
        # Add result details
        result = analysis.result
        if 'label' in result:
            data.append(['Prediction', result['label'].title()])
        if 'confidence' in result:
            confidence_pct = f"{result['confidence'] * 100:.1f}%" if isinstance(result['confidence'], float) else str(result['confidence'])
            data.append(['Confidence', confidence_pct])
        if 'risk_level' in result:
            data.append(['Risk Level', result['risk_level'].title()])
        if 'error' in result:
            data.append(['Error', result['error']])
        
        # Create table
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F3F4F6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1F2937')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E5E7EB'))
        ]))
        
        story.append(table)
        story.append(Spacer(1, 15))
    
    # Additional Notes
    if report_data.additional_notes:
        story.append(Paragraph("📝 Additional Notes", styles['Heading2']))
        story.append(Paragraph(report_data.additional_notes, styles['Normal']))
        story.append(Spacer(1, 15))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#6B7280')
    )
    story.append(Spacer(1, 30))
    story.append(Paragraph("Generated by ScamGuard Fraud Detection System", footer_style))
    story.append(Paragraph("This report contains confidential information", footer_style))
    
    doc.build(story)

def create_word_report(report_data: ReportRequest, output_path: str):
    """Generate Word report from analysis results"""
    if not DOCX_AVAILABLE:
        raise HTTPException(status_code=500, detail="Word generation not available. Install python-docx.")
    
    doc = Document()
    
    # Title
    title = doc.add_heading('🛡️ Fraud Detection Analysis Report', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Case Information
    doc.add_heading('Case Information', level=1)
    case_info = doc.add_paragraph()
    case_info.add_run(f'Case ID: ').bold = True
    case_info.add_run(f'{report_data.case_id}\n')
    case_info.add_run(f'Generated: ').bold = True
    case_info.add_run(f'{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
    case_info.add_run(f'Total Analyses: ').bold = True
    case_info.add_run(f'{len(report_data.analysis_results)}')
    
    # User Information
    if report_data.user_info:
        doc.add_heading('User Information', level=1)
        user_para = doc.add_paragraph()
        for key, value in report_data.user_info.items():
            user_para.add_run(f'{key.title()}: ').bold = True
            user_para.add_run(f'{value}\n')
    
    # Analysis Results
    doc.add_heading('📊 Analysis Results', level=1)
    
    for i, analysis in enumerate(report_data.analysis_results, 1):
        # Analysis header
        doc.add_heading(f'Analysis {i}: {analysis.analysis_type.title()}', level=2)
        
        # Analysis details
        details = doc.add_paragraph()
        details.add_run('Analysis Type: ').bold = True
        details.add_run(f'{analysis.analysis_type.title()}\n')
        details.add_run('Timestamp: ').bold = True
        details.add_run(f'{analysis.timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
        
        if analysis.filename:
            details.add_run('File Name: ').bold = True
            details.add_run(f'{analysis.filename}\n')
        
        if analysis.input_data:
            details.add_run('Input Text: ').bold = True
            display_text = analysis.input_data[:200] + "..." if len(analysis.input_data) > 200 else analysis.input_data
            details.add_run(f'{display_text}\n')
        
        # Results
        result = analysis.result
        results_para = doc.add_paragraph()
        results_para.add_run('Results:\n').bold = True
        
        if 'label' in result:
            results_para.add_run('• Prediction: ').bold = True
            results_para.add_run(f'{result["label"].title()}\n')
        
        if 'confidence' in result:
            results_para.add_run('• Confidence: ').bold = True
            confidence_pct = f"{result['confidence'] * 100:.1f}%" if isinstance(result['confidence'], float) else str(result['confidence'])
            results_para.add_run(f'{confidence_pct}\n')
        
        if 'risk_level' in result:
            results_para.add_run('• Risk Level: ').bold = True
            risk_run = results_para.add_run(f'{result["risk_level"].title()}\n')
            # Color code risk levels
            if result['risk_level'].lower() == 'high':
                risk_run.font.color.rgb = RGBColor(220, 38, 38)  # Red
            elif result['risk_level'].lower() == 'medium':
                risk_run.font.color.rgb = RGBColor(217, 119, 6)  # Orange
            elif result['risk_level'].lower() == 'low':
                risk_run.font.color.rgb = RGBColor(5, 150, 105)  # Green
        
        if 'error' in result:
            results_para.add_run('• Error: ').bold = True
            error_run = results_para.add_run(f'{result["error"]}\n')
            error_run.font.color.rgb = RGBColor(220, 38, 38)  # Red
        
        doc.add_paragraph()  # Add spacing
    
    # Additional Notes
    if report_data.additional_notes:
        doc.add_heading('📝 Additional Notes', level=1)
        doc.add_paragraph(report_data.additional_notes)
    
    # Footer
    doc.add_paragraph()
    footer = doc.add_paragraph('Generated by ScamGuard Fraud Detection System')
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_conf = doc.add_paragraph('This report contains confidential information')
    footer_conf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.save(output_path)

@router.get("/download/pdf/{case_id}")
async def download_pdf_report(case_id: str):
    """Download PDF report by case ID"""
    try:
        # For demo purposes, create a simple report
        from pydantic import BaseModel
        from typing import List, Dict, Any, Optional
        
        # Create sample data for the case
        sample_data = ReportRequest(
            case_id=case_id,
            analysis_results=[{
                "analysis_type": "text",
                "result": {"prediction": "fraudulent", "confidence": 0.95, "risk_level": "high"},
                "input_data": "Sample analysis data",
                "timestamp": "2025-09-14T10:15:00Z"
            }],
            user_info={"generated_by": "ScamGuard System"},
            additional_notes="Sample report for download"
        )
        
        # Create temporary file
        temp_dir = tempfile.gettempdir()
        filename = f"fraud_report_{case_id}.pdf"
        output_path = os.path.join(temp_dir, filename)
        
        # Generate PDF
        create_pdf_report(sample_data, output_path)
        
        return FileResponse(
            path=output_path,
            filename=filename,
            media_type='application/pdf',
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF download failed: {str(e)}")

@router.get("/download/word/{case_id}")
async def download_word_report(case_id: str):
    """Download Word report by case ID"""
    try:
        if not DOCX_AVAILABLE:
            raise HTTPException(status_code=500, detail="Word generation not available - python-docx not installed")
        
        # Create sample data for the case
        sample_data = ReportRequest(
            case_id=case_id,
            analysis_results=[{
                "analysis_type": "text",
                "result": {"prediction": "fraudulent", "confidence": 0.95, "risk_level": "high"},
                "input_data": "Sample analysis data",
                "timestamp": "2025-09-14T10:15:00Z"
            }],
            user_info={"generated_by": "ScamGuard System"},
            additional_notes="Sample report for download"
        )
        
        # Create temporary file
        temp_dir = tempfile.gettempdir()
        filename = f"fraud_report_{case_id}.docx"
        output_path = os.path.join(temp_dir, filename)
        
        # Generate Word document
        create_word_report(sample_data, output_path)
        
        return FileResponse(
            path=output_path,
            filename=filename,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Word download failed: {str(e)}")

@router.post("/generate/pdf")
async def generate_pdf_report(report_request: ReportRequest):
    """Generate and download PDF report"""
    try:
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available - reportlab not installed")
        
        # Create temporary file
        temp_dir = tempfile.gettempdir()
        filename = f"fraud_report_{report_request.case_id}.pdf"
        output_path = os.path.join(temp_dir, filename)
        
        print(f"Generating PDF report at: {output_path}")
        print(f"Report request data: {report_request}")
        
        # Generate PDF
        create_pdf_report(report_request, output_path)
        
        # Verify file was created
        if not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="PDF file was not created")
        
        print(f"PDF file created successfully: {os.path.getsize(output_path)} bytes")
        
        return FileResponse(
            path=output_path,
            filename=filename,
            media_type='application/pdf',
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        print(f"PDF generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

@router.post("/generate/word")
async def generate_word_report(report_request: ReportRequest):
    """Generate and download Word report"""
    try:
        if not DOCX_AVAILABLE:
            raise HTTPException(status_code=500, detail="Word generation not available - python-docx not installed")
        
        # Create temporary file
        temp_dir = tempfile.gettempdir()
        filename = f"fraud_report_{report_request.case_id}.docx"
        output_path = os.path.join(temp_dir, filename)
        
        print(f"Generating Word report at: {output_path}")
        
        # Generate Word document
        create_word_report(report_request, output_path)
        
        # Verify file was created
        if not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="Word file was not created")
        
        print(f"Word file created successfully: {os.path.getsize(output_path)} bytes")
        
        return FileResponse(
            path=output_path,
            filename=filename,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        print(f"Word generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Word generation failed: {str(e)}")

@router.post("/generate/case-id")
async def generate_new_case_id():
    """Generate a new case ID"""
    return {"case_id": generate_case_id()}

@router.get("/health")
async def health_check():
    """Check report generation service health"""
    return {
        "status": "healthy",
        "pdf_available": PDF_AVAILABLE,
        "word_available": DOCX_AVAILABLE,
        "message": "Report generation service is operational"
    }
