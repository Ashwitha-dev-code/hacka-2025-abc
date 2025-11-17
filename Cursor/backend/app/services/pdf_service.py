"""
PDF Generation Service
Generates formatted PDF summaries of vendor submissions
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from typing import Dict, Any, Optional
from datetime import datetime
import logging
import io

logger = logging.getLogger(__name__)


class PDFService:
    """
    PDF Generation Service for vendor submission summaries
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=30,
            alignment=1  # Center
        ))
        
        # Section heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=12,
            spaceBefore=20
        ))
        
        # Field label style
        self.styles.add(ParagraphStyle(
            name='FieldLabel',
            parent=self.styles['Normal'],
            fontSize=10,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#333333')
        ))
        
        # Field value style
        self.styles.add(ParagraphStyle(
            name='FieldValue',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            leftIndent=20
        ))
    
    def generate_vendor_submission_pdf(
        self,
        vendor_data: Dict[str, Any],
        validation_results: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        Generate PDF summary of vendor submission
        
        Args:
            vendor_data: Complete vendor document from Cosmos DB
            validation_results: Optional comprehensive validation results
        
        Returns:
            PDF bytes
        """
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            story = []
            
            # Title
            vendor_name = vendor_data.get("vendor_name", "Vendor")
            title = Paragraph(f"Vendor Onboarding Submission", self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 0.2*inch))
            
            # Vendor info header
            vendor_info = [
                ["Vendor Name:", vendor_name],
                ["Vendor ID:", vendor_data.get("id", "N/A")],
                ["Vendor Email:", vendor_data.get("vendor_email", "N/A")],
                ["Status:", vendor_data.get("status", "N/A")],
                ["Submitted:", vendor_data.get("onboarding_completed_at", vendor_data.get("updated_at", "N/A"))]
            ]
            
            vendor_table = Table(vendor_info, colWidths=[2*inch, 4*inch])
            vendor_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(vendor_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Validation summary (if provided)
            if validation_results:
                validation_passed = validation_results.get("validation_passed", False)
                confidence = validation_results.get("overall_confidence", 0.0)
                total_issues = validation_results.get("total_issues", 0)
                critical_issues = validation_results.get("critical_issues", 0)
                
                status_text = "PASSED" if validation_passed else "REQUIRES REVIEW"
                status_color = colors.HexColor('#28a745') if validation_passed else colors.HexColor('#dc3545')
                
                validation_info = [
                    ["Validation Status:", status_text],
                    ["Confidence Score:", f"{confidence:.1%}"],
                    ["Total Issues:", str(total_issues)],
                    ["Critical Issues:", str(critical_issues)]
                ]
                
                validation_table = Table(validation_info, colWidths=[2*inch, 4*inch])
                validation_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
                    ('TEXTCOLOR', (1, 0), (1, 0), status_color),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey)
                ]))
                story.append(Paragraph("Validation Summary", self.styles['SectionHeading']))
                story.append(validation_table)
                story.append(Spacer(1, 0.2*inch))
            
            # Form sections
            form_sections = [
                ("Business Details", vendor_data.get("business_details")),
                ("Contact Information", vendor_data.get("contact_details")),
                ("Banking & Payment", vendor_data.get("banking_details")),
                ("Compliance & Certifications", vendor_data.get("compliance_details"))
            ]
            
            for section_name, form_data in form_sections:
                if form_data:
                    story.append(PageBreak() if story else Spacer(1, 0.2*inch))
                    story.append(Paragraph(section_name, self.styles['SectionHeading']))
                    
                    # Create table for form fields
                    field_rows = []
                    for field_name, field_value in form_data.items():
                        # Skip metadata fields
                        if field_name in ["document_url", "completed_at", "validation_results"]:
                            continue
                        
                        if field_value is not None:
                            field_display = field_name.replace('_', ' ').title()
                            field_rows.append([field_display, str(field_value)])
                    
                    if field_rows:
                        field_table = Table(field_rows, colWidths=[2.5*inch, 3.5*inch])
                        field_table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                            ('FONTSIZE', (0, 0), (-1, -1), 10),
                            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                            ('TOPPADDING', (0, 0), (-1, -1), 6),
                            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                            ('VALIGN', (0, 0), (-1, -1), 'TOP')
                        ]))
                        story.append(field_table)
                        story.append(Spacer(1, 0.2*inch))
            
            # Footer
            story.append(Spacer(1, 0.3*inch))
            footer_text = f"Generated on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}"
            story.append(Paragraph(footer_text, self.styles['Normal']))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF bytes
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            logger.info(f"PDF generated successfully for vendor: {vendor_data.get('id')}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"PDF generation failed: {str(e)}", exc_info=True)
            raise

    def generate_vendor_list_pdf(
        self,
        vendor_summary: Dict[str, Any]
    ) -> bytes:
        """
        Generate PDF report of vendor list
        
        Args:
            vendor_summary: Dictionary containing vendors list and metadata
        
        Returns:
            PDF bytes
        """
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            story = []
            
            # Title
            title = Paragraph("Vendor List Report", self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 0.2*inch))
            
            # Summary info
            summary_info = [
                ["Total Vendors:", str(vendor_summary.get("total_vendors", 0))],
                ["Exported At:", vendor_summary.get("exported_at", "N/A")],
            ]
            
            filters = vendor_summary.get("filters", {})
            if filters.get("status"):
                summary_info.append(["Status Filter:", filters["status"]])
            if filters.get("category"):
                summary_info.append(["Category Filter:", filters["category"]])
            if filters.get("search"):
                summary_info.append(["Search Term:", filters["search"]])
            
            summary_table = Table(summary_info, colWidths=[2*inch, 4*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(summary_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Vendor list table
            vendors = vendor_summary.get("vendors", [])
            if vendors:
                story.append(Paragraph("Vendor List", self.styles['SectionHeading']))
                
                # Table headers
                headers = [["Vendor Name", "Email", "Status", "Category", "Created"]]
                
                # Table data
                table_data = headers.copy()
                for vendor in vendors:
                    table_data.append([
                        vendor.get("vendor_name", "N/A")[:30],  # Truncate long names
                        vendor.get("vendor_email", "N/A")[:30],
                        vendor.get("status", "N/A"),
                        vendor.get("vendor_category", "N/A")[:20] if vendor.get("vendor_category") else "N/A",
                        vendor.get("created_at", "N/A")[:10] if vendor.get("created_at") else "N/A"
                    ])
                
                vendor_table = Table(table_data, colWidths=[1.5*inch, 1.8*inch, 1.2*inch, 1*inch, 1*inch])
                vendor_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
                ]))
                story.append(vendor_table)
            else:
                story.append(Paragraph("No vendors found matching the criteria.", self.styles['Normal']))
            
            # Footer
            story.append(Spacer(1, 0.3*inch))
            footer_text = f"Generated on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}"
            story.append(Paragraph(footer_text, self.styles['Normal']))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF bytes
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            logger.info(f"Vendor list PDF generated successfully: {len(vendors)} vendors")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Vendor list PDF generation failed: {str(e)}", exc_info=True)
            raise


# Singleton instance
_pdf_service: Optional[PDFService] = None


def get_pdf_service() -> PDFService:
    """Get PDF service instance"""
    global _pdf_service
    if _pdf_service is None:
        _pdf_service = PDFService()
    return _pdf_service

