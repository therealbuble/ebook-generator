from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image
)
from reportlab.lib import colors
from datetime import datetime
import os
import logging
from typing import Optional
from app.models import CompleteEbook
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class PDFGenerator:
    """Service for generating professional PDF eBooks"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.output_dir = "./output/pdfs"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the PDF"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='BookTitle',
            parent=self.styles['Title'],
            fontSize=36,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='BookSubtitle',
            parent=self.styles['Normal'],
            fontSize=18,
            textColor=colors.HexColor('#4a4a4a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Chapter title style
        self.styles.add(ParagraphStyle(
            name='ChapterTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=18,
            spaceBefore=24,
            fontName='Helvetica-Bold'
        ))
        
        # Section heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='BookBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            fontName='Helvetica'
        ))
    
    async def generate_pdf(self, ebook: CompleteEbook, job_id: str) -> str:
        """Generate a complete PDF from the eBook"""
        
        filename = f"{job_id}_{ebook.metadata.book_title.replace(' ', '_')}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72,
        )
        
        # Build the PDF content
        story = []
        
        # Add cover page
        story.extend(self._create_cover_page(ebook))
        story.append(PageBreak())
        
        # Add table of contents
        story.extend(self._create_table_of_contents(ebook))
        story.append(PageBreak())
        
        # Add all chapters
        for chapter in ebook.chapters:
            story.extend(self._create_chapter_pages(chapter))
            story.append(PageBreak())
        
        # Build PDF
        doc.build(
            story,
            onFirstPage=self._add_header_footer,
            onLaterPages=self._add_header_footer
        )
        
        logger.info(f"PDF generated successfully: {filepath}")
        return filepath
    
    def _create_cover_page(self, ebook: CompleteEbook) -> list:
        """Create the cover page"""
        
        content = []
        
        # Add some space from top
        content.append(Spacer(1, 2*inch))
        
        # Title
        title = Paragraph(
            ebook.metadata.book_title,
            self.styles['BookTitle']
        )
        content.append(title)
        
        # Subtitle if exists
        if ebook.metadata.subtitle:
            subtitle = Paragraph(
                ebook.metadata.subtitle,
                self.styles['BookSubtitle']
            )
            content.append(subtitle)
        
        content.append(Spacer(1, 0.5*inch))
        
        # Metadata
        metadata_text = f"""
        <para align="center">
        <b>Target Audience:</b> {ebook.metadata.target_audience}<br/>
        <b>Pages:</b> {ebook.total_pages}<br/>
        <b>Words:</b> {ebook.total_words:,}<br/>
        <b>Generated:</b> {ebook.generated_at.strftime('%B %d, %Y')}
        </para>
        """
        
        metadata = Paragraph(metadata_text, self.styles['Normal'])
        content.append(metadata)
        
        content.append(Spacer(1, 1*inch))
        
        # Key themes
        themes_title = Paragraph("<b>Key Themes:</b>", self.styles['Heading2'])
        content.append(themes_title)
        
        for theme in ebook.metadata.key_themes:
            theme_item = Paragraph(f"• {theme}", self.styles['Normal'])
            content.append(theme_item)
        
        return content
    
    def _create_table_of_contents(self, ebook: CompleteEbook) -> list:
        """Create table of contents"""
        
        content = []
        
        # TOC Title
        toc_title = Paragraph("Table of Contents", self.styles['ChapterTitle'])
        content.append(toc_title)
        content.append(Spacer(1, 0.3*inch))
        
        # TOC entries
        for chapter in ebook.metadata.chapters:
            chapter_entry = Paragraph(
                f"<b>Chapter {chapter.chapter_number}:</b> {chapter.title}",
                self.styles['Normal']
            )
            content.append(chapter_entry)
            
            # Add subsections
            for subsection in chapter.subsections:
                subsection_entry = Paragraph(
                    f"&nbsp;&nbsp;&nbsp;&nbsp;• {subsection.title}",
                    self.styles['Normal']
                )
                content.append(subsection_entry)
            
            content.append(Spacer(1, 0.1*inch))
        
        return content
    
    def _create_chapter_pages(self, chapter) -> list:
        """Create pages for a single chapter"""
        
        content = []
        
        # Chapter title
        chapter_title = Paragraph(
            f"Chapter {chapter.chapter_number}: {chapter.title}",
            self.styles['ChapterTitle']
        )
        content.append(chapter_title)
        content.append(Spacer(1, 0.2*inch))
        
        # Split content into paragraphs
        paragraphs = chapter.content.split('\n\n')
        
        for para_text in paragraphs:
            if not para_text.strip():
                continue
            
            # Check if it's a heading (common patterns)
            if self._is_heading(para_text):
                heading = Paragraph(para_text, self.styles['SectionHeading'])
                content.append(heading)
            else:
                # Regular paragraph
                paragraph = Paragraph(para_text, self.styles['BookBody'])
                content.append(paragraph)
        
        return content
    
    def _is_heading(self, text: str) -> bool:
        """Check if text is likely a heading"""
        
        # Simple heuristics
        if len(text) < 100 and text.strip().endswith(':'):
            return True
        
        if text.isupper() and len(text) < 100:
            return True
        
        # Check for common heading patterns
        heading_keywords = ['introduction', 'overview', 'conclusion', 'summary']
        if any(keyword in text.lower() for keyword in heading_keywords) and len(text) < 100:
            return True
        
        return False
    
    def _add_header_footer(self, canvas, doc):
        """Add header and footer to each page"""
        
        canvas.saveState()
        
        # Footer with page number
        footer_text = f"Page {doc.page}"
        canvas.setFont('Helvetica', 9)
        canvas.drawCentredString(
            letter[0] / 2,
            0.5 * inch,
            footer_text
        )
        
        canvas.restoreState()