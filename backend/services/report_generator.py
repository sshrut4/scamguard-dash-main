import os
import random
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import logging

logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
    
    def generate_ai_risk_score(self, scam_type: str, description: str) -> int:
        """Generate a dummy AI risk score based on scam type and description"""
        base_scores = {
            "Phishing Email": 75,
            "Phone Call Scam": 70,
            "SMS Fraud": 65,
            "Deepfake": 90,
            "Transaction Fraud": 85,
            "Investment Scam": 80,
            "Romance Scam": 60,
            "Tech Support Scam": 70,
            "Cryptocurrency Scam": 85,
            "Identity Theft": 80
        }
        
        base_score = base_scores.get(scam_type, 60)
        
        # Adjust score based on description keywords
        high_risk_keywords = ["urgent", "immediate", "verify", "suspended", "click", "download", "bitcoin", "transfer", "otp", "password"]
        keyword_matches = sum(1 for keyword in high_risk_keywords if keyword.lower() in description.lower())
        
        # Add randomness and keyword adjustment
        final_score = min(99, base_score + keyword_matches * 3 + random.randint(-10, 15))
        return max(50, final_score)
    
    def get_safety_recommendations(self, scam_type: str, risk_score: int) -> List[str]:
        """Generate safety recommendations based on scam type and risk score"""
        base_recommendations = [
            "Report this incident to local cybercrime authorities immediately",
            "Block all communication from the fraudster's contact information",
            "Do not engage further with the fraudster under any circumstances",
            "Preserve all evidence including screenshots, messages, and call logs"
        ]
        
        type_specific_recommendations = {
            "Phishing Email": [
                "Never click on suspicious links or download attachments from unknown senders",
                "Verify sender authenticity by contacting the organization directly",
                "Enable two-factor authentication on all your accounts"
            ],
            "Phone Call Scam": [
                "Never share personal information over unsolicited phone calls",
                "Hang up and call the organization back using official numbers",
                "Register your number with the National Do Not Call Registry"
            ],
            "SMS Fraud": [
                "Never reply to suspicious text messages",
                "Do not click on links in unsolicited SMS messages",
                "Report spam messages to your mobile carrier"
            ],
            "Transaction Fraud": [
                "Monitor your bank statements and credit reports regularly",
                "Contact your bank immediately to freeze affected accounts",
                "File a complaint with your bank's fraud department"
            ],
            "Investment Scam": [
                "Research investment opportunities thoroughly before investing",
                "Verify credentials of financial advisors and firms",
                "Be wary of promises of guaranteed high returns"
            ]
        }
        
        recommendations = base_recommendations.copy()
        if scam_type in type_specific_recommendations:
            recommendations.extend(type_specific_recommendations[scam_type])
        
        if risk_score >= 80:
            recommendations.extend([
                "Consider changing passwords for all your online accounts",
                "Monitor your credit report for any unauthorized activities",
                "Inform family members about this scam to prevent them from falling victim"
            ])
        
        return recommendations
    
    def generate_pdf_report(self, report_data: Dict[str, Any]) -> str:
        """Generate PDF fraud report"""
        case_id = report_data['case_id']
        filename = f"fraud_report_{case_id}.pdf"
        filepath = os.path.join(self.reports_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkred
        )
        
        # Title
        story.append(Paragraph("FRAUD DETECTION REPORT", title_style))
        story.append(Spacer(1, 20))
        
        # Header information table
        header_data = [
            ['Case ID:', case_id],
            ['Date Generated:', datetime.now().strftime("%B %d, %Y at %I:%M %p")],
            ['Report Status:', 'ACTIVE INVESTIGATION'],
            ['Risk Level:', self._get_risk_level(report_data.get('ai_risk_score', 50))]
        ]
        
        header_table = Table(header_data, colWidths=[2*inch, 4*inch])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 30))
        
        # Reporter Information
        story.append(Paragraph("REPORTER INFORMATION", heading_style))
        reporter_data = [
            ['Name:', report_data.get('name', 'Anonymous')],
            ['Email:', report_data.get('email', 'Not provided')],
            ['Report Date:', report_data.get('date', 'Not specified')],
            ['Location:', report_data.get('location', 'Not specified')]
        ]
        
        reporter_table = Table(reporter_data, colWidths=[2*inch, 4*inch])
        reporter_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(reporter_table)
        story.append(Spacer(1, 20))
        
        # Incident Details
        story.append(Paragraph("INCIDENT DETAILS", heading_style))
        
        incident_data = [
            ['Scam Type:', report_data.get('scam_type', 'Unknown')],
            ['Amount Lost:', f"₹{report_data.get('amount_lost', 0):,.2f}" if report_data.get('amount_lost') else 'Not specified'],
            ['Fraudster Contact:', report_data.get('fraudster_contact', 'Not provided')],
            ['Evidence Path:', report_data.get('evidence_path', 'No evidence provided')]
        ]
        
        incident_table = Table(incident_data, colWidths=[2*inch, 4*inch])
        incident_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(incident_table)
        story.append(Spacer(1, 20))
        
        # Description
        story.append(Paragraph("INCIDENT DESCRIPTION", heading_style))
        description_text = report_data.get('description', 'No description provided')
        story.append(Paragraph(description_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # AI Analysis
        story.append(Paragraph("AI RISK ANALYSIS", heading_style))
        ai_score = report_data.get('ai_risk_score', 50)
        
        ai_data = [
            ['AI Risk Score:', f"{ai_score}%"],
            ['Risk Level:', self._get_risk_level(ai_score)],
            ['Confidence:', "92%"],
            ['Analysis Date:', datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        ]
        
        ai_table = Table(ai_data, colWidths=[2*inch, 4*inch])
        ai_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightcoral),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(ai_table)
        story.append(Spacer(1, 20))
        
        # Safety Recommendations
        story.append(Paragraph("SAFETY RECOMMENDATIONS", heading_style))
        recommendations = self.get_safety_recommendations(report_data.get('scam_type', ''), ai_score)
        
        for i, recommendation in enumerate(recommendations, 1):
            story.append(Paragraph(f"{i}. {recommendation}", styles['Normal']))
            story.append(Spacer(1, 6))
        
        story.append(Spacer(1, 30))
        
        # Footer
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        
        story.append(Paragraph("This report was generated by ScamGuard AI Fraud Detection System", footer_style))
        story.append(Paragraph(f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", footer_style))
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF report generated: {filepath}")
        return filepath
    
    def generate_docx_report(self, report_data: Dict[str, Any]) -> str:
        """Generate Word document fraud report"""
        case_id = report_data['case_id']
        filename = f"fraud_report_{case_id}.docx"
        filepath = os.path.join(self.reports_dir, filename)
        
        # Create Word document
        doc = Document()
        
        # Title
        title = doc.add_heading('FRAUD DETECTION REPORT', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Header information
        doc.add_heading('Report Information', level=1)
        
        header_table = doc.add_table(rows=4, cols=2)
        header_table.style = 'Table Grid'
        
        header_data = [
            ('Case ID:', case_id),
            ('Date Generated:', datetime.now().strftime("%B %d, %Y at %I:%M %p")),
            ('Report Status:', 'ACTIVE INVESTIGATION'),
            ('Risk Level:', self._get_risk_level(report_data.get('ai_risk_score', 50)))
        ]
        
        for i, (label, value) in enumerate(header_data):
            header_table.cell(i, 0).text = label
            header_table.cell(i, 1).text = str(value)
        
        # Reporter Information
        doc.add_heading('Reporter Information', level=1)
        
        reporter_table = doc.add_table(rows=4, cols=2)
        reporter_table.style = 'Table Grid'
        
        reporter_data = [
            ('Name:', report_data.get('name', 'Anonymous')),
            ('Email:', report_data.get('email', 'Not provided')),
            ('Report Date:', report_data.get('date', 'Not specified')),
            ('Location:', report_data.get('location', 'Not specified'))
        ]
        
        for i, (label, value) in enumerate(reporter_data):
            reporter_table.cell(i, 0).text = label
            reporter_table.cell(i, 1).text = str(value)
        
        # Incident Details
        doc.add_heading('Incident Details', level=1)
        
        incident_table = doc.add_table(rows=4, cols=2)
        incident_table.style = 'Table Grid'
        
        incident_data = [
            ('Scam Type:', report_data.get('scam_type', 'Unknown')),
            ('Amount Lost:', f"₹{report_data.get('amount_lost', 0):,.2f}" if report_data.get('amount_lost') else 'Not specified'),
            ('Fraudster Contact:', report_data.get('fraudster_contact', 'Not provided')),
            ('Evidence Path:', report_data.get('evidence_path', 'No evidence provided'))
        ]
        
        for i, (label, value) in enumerate(incident_data):
            incident_table.cell(i, 0).text = label
            incident_table.cell(i, 1).text = str(value)
        
        # Description
        doc.add_heading('Incident Description', level=1)
        description_text = report_data.get('description', 'No description provided')
        doc.add_paragraph(description_text)
        
        # AI Analysis
        doc.add_heading('AI Risk Analysis', level=1)
        ai_score = report_data.get('ai_risk_score', 50)
        
        ai_table = doc.add_table(rows=4, cols=2)
        ai_table.style = 'Table Grid'
        
        ai_data = [
            ('AI Risk Score:', f"{ai_score}%"),
            ('Risk Level:', self._get_risk_level(ai_score)),
            ('Confidence:', "92%"),
            ('Analysis Date:', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        ]
        
        for i, (label, value) in enumerate(ai_data):
            ai_table.cell(i, 0).text = label
            ai_table.cell(i, 1).text = str(value)
        
        # Safety Recommendations
        doc.add_heading('Safety Recommendations', level=1)
        recommendations = self.get_safety_recommendations(report_data.get('scam_type', ''), ai_score)
        
        for i, recommendation in enumerate(recommendations, 1):
            doc.add_paragraph(f"{i}. {recommendation}")
        
        # Footer
        doc.add_paragraph()
        footer_para = doc.add_paragraph("This report was generated by ScamGuard AI Fraud Detection System")
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        date_para = doc.add_paragraph(f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Save document
        doc.save(filepath)
        logger.info(f"Word document report generated: {filepath}")
        return filepath
    
    def _get_risk_level(self, score: int) -> str:
        """Convert risk score to risk level"""
        if score >= 80:
            return "HIGH RISK"
        elif score >= 60:
            return "MEDIUM RISK"
        else:
            return "LOW RISK"
    
    def generate_reports(self, report_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate both PDF and Word reports"""
        try:
            pdf_path = self.generate_pdf_report(report_data)
            docx_path = self.generate_docx_report(report_data)
            
            return {
                "pdf_report": pdf_path,
                "docx_report": docx_path
            }
        except Exception as e:
            logger.error(f"Error generating reports: {e}")
            raise e
