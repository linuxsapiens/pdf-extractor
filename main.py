from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import PyPDF2
import pdfplumber
import io
import magic
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="PDF Text Extractor",
    description="API to extract text and form fields from PDF files",
    version="1.0.0"
)

class FormField(BaseModel):
    field_name: str
    field_type: str
    field_value: Optional[str] = None
    page_number: int
    coordinates: Optional[Dict[str, float]] = None
    additional_info: Optional[Dict[str, Any]] = None

class PDFExtractionResult(BaseModel):
    text_content: str
    form_fields: List[FormField]
    metadata: Dict[str, Any]
    total_pages: int
    extraction_info: Dict[str, Any]
    pdf_type: str  # "text_based", "image_based", "mixed", "unknown"

def validate_pdf_file(file_content: bytes) -> bool:
    """Validates that the file is a valid PDF"""
    try:
        mime_type = magic.from_buffer(file_content, mime=True)
        return mime_type == "application/pdf"
    except Exception as e:
        logger.error(f"Error validating file: {e}")
        return False

def analyze_pdf_type(pdf_file: io.BytesIO) -> Dict[str, Any]:
    """Analyzes the PDF to determine if it's text-based, image-based, or mixed"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        total_pages = len(pdf_reader.pages)
        
        text_pages = 0
        image_pages = 0
        pages_with_text = 0
        pages_with_images = 0
        total_text_length = 0
        
        for page_num, page in enumerate(pdf_reader.pages, 1):
            try:
                # Extract text from page
                page_text = page.extract_text()
                text_length = len(page_text.strip()) if page_text else 0
                total_text_length += text_length
                
                if text_length > 0:
                    text_pages += 1
                    pages_with_text += 1
                
                # Check for images in page
                if '/XObject' in page['/Resources']:
                    xobject = page['/Resources']['/XObject']
                    for obj in xobject:
                        if xobject[obj]['/Subtype'] == '/Image':
                            image_pages += 1
                            pages_with_images += 1
                            break
                
                # Additional check: if page has no text but has content, it might be image-based
                if text_length == 0 and '/Contents' in page:
                    image_pages += 1
                
            except Exception as e:
                logger.warning(f"Error analyzing page {page_num}: {e}")
                continue
        
        # Determine PDF type based on analysis
        pdf_type = "unknown"
        confidence = 0.0
        
        if total_pages == 0:
            pdf_type = "unknown"
            confidence = 0.0
        elif text_pages == total_pages and image_pages == 0:
            pdf_type = "text_based"
            confidence = 1.0
        elif text_pages == 0 and image_pages == total_pages:
            pdf_type = "image_based"
            confidence = 1.0
        elif text_pages > 0 and image_pages > 0:
            pdf_type = "mixed"
            confidence = 0.8
        elif text_pages > 0:
            # Some pages have text, but not all
            text_ratio = text_pages / total_pages
            if text_ratio > 0.7:
                pdf_type = "text_based"
                confidence = 0.9
            elif text_ratio > 0.3:
                pdf_type = "mixed"
                confidence = 0.7
            else:
                pdf_type = "image_based"
                confidence = 0.6
        elif image_pages > 0:
            # Some pages have images, but not all
            image_ratio = image_pages / total_pages
            if image_ratio > 0.7:
                pdf_type = "image_based"
                confidence = 0.9
            elif image_ratio > 0.3:
                pdf_type = "mixed"
                confidence = 0.7
            else:
                pdf_type = "text_based"
                confidence = 0.6
        else:
            # No clear indicators, check text length
            if total_text_length > 100:
                pdf_type = "text_based"
                confidence = 0.8
            elif total_text_length > 0:
                pdf_type = "mixed"
                confidence = 0.5
            else:
                pdf_type = "image_based"
                confidence = 0.7
        
        return {
            'pdf_type': pdf_type,
            'confidence': confidence,
            'total_pages': total_pages,
            'pages_with_text': pages_with_text,
            'pages_with_images': pages_with_images,
            'total_text_length': total_text_length,
            'text_pages_ratio': pages_with_text / total_pages if total_pages > 0 else 0,
            'image_pages_ratio': pages_with_images / total_pages if total_pages > 0 else 0
        }
        
    except Exception as e:
        logger.error(f"Error analyzing PDF type: {e}")
        return {
            'pdf_type': 'unknown',
            'confidence': 0.0,
            'total_pages': 0,
            'pages_with_text': 0,
            'pages_with_images': 0,
            'total_text_length': 0,
            'text_pages_ratio': 0,
            'image_pages_ratio': 0
        }

def extract_text_with_pypdf2(pdf_file: io.BytesIO) -> Dict[str, Any]:
    """Extracts text using PyPDF2"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text_content = ""
        metadata = {}
        
        # Extract metadata
        if pdf_reader.metadata:
            metadata = {
                'title': pdf_reader.metadata.get('/Title', ''),
                'author': pdf_reader.metadata.get('/Author', ''),
                'subject': pdf_reader.metadata.get('/Subject', ''),
                'creator': pdf_reader.metadata.get('/Creator', ''),
                'producer': pdf_reader.metadata.get('/Producer', ''),
                'creation_date': str(pdf_reader.metadata.get('/CreationDate', '')),
                'modification_date': str(pdf_reader.metadata.get('/ModDate', ''))
            }
        
        # Extract text from each page
        for page_num, page in enumerate(pdf_reader.pages, 1):
            try:
                page_text = page.extract_text()
                if page_text:
                    text_content += f"\n--- Page {page_num} ---\n{page_text}\n"
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num}: {e}")
                text_content += f"\n--- Page {page_num} ---\n[Error extracting text]\n"
        
        return {
            'text_content': text_content.strip(),
            'metadata': metadata,
            'total_pages': len(pdf_reader.pages)
        }
    except Exception as e:
        logger.error(f"Error with PyPDF2: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF with PyPDF2: {str(e)}")

def extract_form_fields_with_pdfplumber(pdf_file: io.BytesIO) -> List[FormField]:
    """Extracts form fields using pdfplumber with improved methods"""
    form_fields = []
    extraction_info = {
        'total_annotations': 0,
        'widget_annotations': 0,
        'form_fields_found': 0,
        'pages_with_annotations': 0
    }
    
    try:
        with pdfplumber.open(pdf_file) as pdf:
            logger.info(f"Processing PDF with {len(pdf.pages)} pages")
            
            for page_num, page in enumerate(pdf.pages, 1):
                logger.info(f"Processing page {page_num}")
                page_annotations = 0
                
                try:
                    # Method 1: Search for widget annotations
                    if hasattr(page, 'annotations') and page.annotations:
                        logger.info(f"Page {page_num}: Found {len(page.annotations)} annotations")
                        extraction_info['total_annotations'] += len(page.annotations)
                        
                        for annot in page.annotations:
                            page_annotations += 1
                            logger.info(f"Annotation {page_annotations}: type={annot.get('subtype')}, flags={annot.get('F')}")
                            
                            if annot.get('subtype') == '/Widget':
                                extraction_info['widget_annotations'] += 1
                                field_info = _extract_widget_field(annot, page_num)
                                if field_info:
                                    form_fields.append(field_info)
                                    extraction_info['form_fields_found'] += 1
                    
                    # Method 2: Search for form fields using extract_form_fields
                    try:
                        forms = page.extract_form_fields()
                        logger.info(f"Page {page_num}: extract_form_fields found {len(forms)} fields")
                        
                        for field_name, field_value in forms.items():
                            # Avoid duplicates
                            if not any(f.field_name == field_name and f.page_number == page_num for f in form_fields):
                                field_info = FormField(
                                    field_name=field_name,
                                    field_type='form_field',
                                    field_value=str(field_value) if field_value else None,
                                    page_number=page_num,
                                    coordinates=None,
                                    additional_info={'source': 'extract_form_fields', 'value_type': type(field_value).__name__}
                                )
                                form_fields.append(field_info)
                                extraction_info['form_fields_found'] += 1
                    except Exception as e:
                        logger.warning(f"Error in extract_form_fields page {page_num}: {e}")
                    
                    # Method 3: Search in the page dictionary
                    try:
                        page_dict = page.page_obj
                        if hasattr(page_dict, 'get') and page_dict.get('/Annots'):
                            logger.info(f"Page {page_num}: Found annotations in page dictionary")
                            annotations = page_dict['/Annots']
                            if isinstance(annotations, list):
                                for annot_ref in annotations:
                                    if hasattr(annot_ref, 'get_object'):
                                        annot_obj = annot_ref.get_object()
                                        if annot_obj.get('/Subtype') == '/Widget':
                                            field_info = _extract_widget_field(annot_obj, page_num)
                                            if field_info:
                                                form_fields.append(field_info)
                                                extraction_info['form_fields_found'] += 1
                    except Exception as e:
                        logger.warning(f"Error processing page dictionary {page_num}: {e}")
                    
                    # Method 4: Search for fields using PyPDF2 as well
                    try:
                        pdf_file.seek(0)  # Reset for PyPDF2
                        pdf_reader = PyPDF2.PdfReader(pdf_file)
                        if page_num <= len(pdf_reader.pages):
                            page_obj = pdf_reader.pages[page_num - 1]
                            if '/Annots' in page_obj:
                                logger.info(f"Page {page_num}: PyPDF2 found annotations")
                                for annot in page_obj['/Annots']:
                                    if annot.get_object().get('/Subtype') == '/Widget':
                                        field_info = _extract_pypdf2_widget_field(annot.get_object(), page_num)
                                        if field_info:
                                            form_fields.append(field_info)
                                            extraction_info['form_fields_found'] += 1
                    except Exception as e:
                        logger.warning(f"Error processing with PyPDF2 page {page_num}: {e}")
                    
                    if page_annotations > 0:
                        extraction_info['pages_with_annotations'] += 1
                        
                except Exception as e:
                    logger.warning(f"Error processing page {page_num} for form fields: {e}")
                    continue
                    
    except Exception as e:
        logger.error(f"Error with pdfplumber: {e}")
    
    logger.info(f"Extraction information: {extraction_info}")
    return form_fields

def _extract_widget_field(annot: Dict, page_num: int) -> Optional[FormField]:
    """Extracts information from a widget field"""
    try:
        field_name = annot.get('T', '') or annot.get('/T', '')
        field_type = 'unknown'
        field_value = ''
        
        # Determine field type
        field_type_code = annot.get('FT') or annot.get('/FT')
        if field_type_code == '/Tx':
            field_type = 'text'
        elif field_type_code == '/Btn':
            field_type = 'button'
        elif field_type_code == '/Ch':
            field_type = 'choice'
        elif field_type_code == '/Sig':
            field_type = 'signature'
        
        # Extract value
        field_value_raw = annot.get('V') or annot.get('/V')
        if field_value_raw:
            field_value = str(field_value_raw)
        
        # Extract coordinates
        coordinates = None
        rect = annot.get('Rect') or annot.get('/Rect')
        if rect and len(rect) >= 4:
            coordinates = {
                'x1': float(rect[0]),
                'y1': float(rect[1]),
                'x2': float(rect[2]),
                'y2': float(rect[3])
            }
        
        # Additional information
        additional_info = {
            'source': 'widget_annotation',
            'field_type_code': field_type_code,
            'flags': annot.get('F'),
            'appearance_state': annot.get('AS'),
            'max_length': annot.get('MaxLen')
        }
        
        return FormField(
            field_name=field_name,
            field_type=field_type,
            field_value=field_value,
            page_number=page_num,
            coordinates=coordinates,
            additional_info=additional_info
        )
    except Exception as e:
        logger.warning(f"Error extracting widget field: {e}")
        return None

def _extract_pypdf2_widget_field(annot_obj, page_num: int) -> Optional[FormField]:
    """Extracts information from a widget field using PyPDF2"""
    try:
        field_name = annot_obj.get('/T', '')
        field_type = 'unknown'
        field_value = ''
        
        # Determine field type
        field_type_code = annot_obj.get('/FT')
        if field_type_code == '/Tx':
            field_type = 'text'
        elif field_type_code == '/Btn':
            field_type = 'button'
        elif field_type_code == '/Ch':
            field_type = 'choice'
        elif field_type_code == '/Sig':
            field_type = 'signature'
        
        # Extract value
        field_value_raw = annot_obj.get('/V')
        if field_value_raw:
            field_value = str(field_value_raw)
        
        # Extract coordinates
        coordinates = None
        rect = annot_obj.get('/Rect')
        if rect and len(rect) >= 4:
            coordinates = {
                'x1': float(rect[0]),
                'y1': float(rect[1]),
                'x2': float(rect[2]),
                'y2': float(rect[3])
            }
        
        additional_info = {
            'source': 'pypdf2_widget',
            'field_type_code': field_type_code
        }
        
        return FormField(
            field_name=field_name,
            field_type=field_type,
            field_value=field_value,
            page_number=page_num,
            coordinates=coordinates,
            additional_info=additional_info
        )
    except Exception as e:
        logger.warning(f"Error extracting PyPDF2 widget field: {e}")
        return None

@app.post("/extract-pdf", response_model=PDFExtractionResult)
async def extract_pdf(file: UploadFile = File(...)):
    """
    Extracts text and form fields from a PDF file
    
    Args:
        file: PDF file to process
        
    Returns:
        PDFExtractionResult: Contains extracted text, form fields and metadata
    """
    try:
        # Read file content
        file_content = await file.read()
        
        # Validate that it's a PDF
        if not validate_pdf_file(file_content):
            raise HTTPException(status_code=400, detail="The file must be a valid PDF")
        
        # Create BytesIO object for processing
        pdf_file = io.BytesIO(file_content)
        
        # Analyze PDF type first
        pdf_analysis = analyze_pdf_type(pdf_file)
        logger.info(f"PDF analysis: {pdf_analysis}")
        
        # Reset file for text extraction
        pdf_file.seek(0)
        
        # Extract text and metadata with PyPDF2
        text_result = extract_text_with_pypdf2(pdf_file)
        
        # Reset file for pdfplumber
        pdf_file.seek(0)
        
        # Extract form fields with pdfplumber
        form_fields = extract_form_fields_with_pdfplumber(pdf_file)
        
        # Extraction information
        extraction_info = {
            'form_fields_detected': len(form_fields),
            'text_extracted': len(text_result['text_content']) > 0,
            'metadata_extracted': bool(text_result['metadata']),
            'pdf_analysis': pdf_analysis
        }
        
        # Add warning for image-based PDFs
        if pdf_analysis['pdf_type'] == 'image_based' and len(text_result['text_content'].strip()) == 0:
            text_result['text_content'] = "[WARNING: This PDF appears to be image-based (scanned document). No text could be extracted. OCR would be required to extract text from images.]"
        
        return PDFExtractionResult(
            text_content=text_result['text_content'],
            form_fields=form_fields,
            metadata=text_result['metadata'],
            total_pages=text_result['total_pages'],
            extraction_info=extraction_info,
            pdf_type=pdf_analysis['pdf_type']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "PDF Text Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "extract_pdf": "/extract-pdf",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "PDF Text Extractor"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 