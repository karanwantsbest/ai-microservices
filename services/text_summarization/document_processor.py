"""
Document processing for text extraction from various file formats
"""
import os
import tempfile
from typing import BinaryIO
from fastapi import UploadFile
import logging

# Document processing imports
try:
    import PyPDF2
    from pypdf import PdfReader
except ImportError:
    PyPDF2 = None
    PdfReader = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """
    Process various document formats to extract text content
    """
    
    def __init__(self):
        self.max_file_size = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB default
    
    async def process_document(self, file: UploadFile) -> str:
        """
        Process uploaded document and extract text content
        """
        # Validate file size
        content = await file.read()
        if len(content) > self.max_file_size:
            raise ValueError(f"File size exceeds maximum allowed size of {self.max_file_size} bytes")
        
        # Reset file pointer
        await file.seek(0)
        
        # Determine file type and process accordingly
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension == '.pdf':
            return await self._process_pdf(file)
        elif file_extension == '.docx':
            return await self._process_docx(file)
        elif file_extension == '.txt':
            return await self._process_txt(file)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
    
    async def _process_pdf(self, file: UploadFile) -> str:
        """Extract text from PDF file"""
        try:
            content = await file.read()
            
            # Try pypdf first (newer library)
            if PdfReader:
                try:
                    # Create temporary file
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(content)
                        tmp_file.flush()
                        
                        reader = PdfReader(tmp_file.name)
                        text = ""
                        
                        for page in reader.pages:
                            text += page.extract_text() + "\n"
                        
                        # Clean up temporary file
                        os.unlink(tmp_file.name)
                        
                        return text.strip()
                except Exception as e:
                    logger.warning(f"pypdf failed, trying PyPDF2: {e}")
            
            # Fallback to PyPDF2
            if PyPDF2:
                try:
                    import io
                    pdf_file = io.BytesIO(content)
                    pdf_reader = PyPDF2.PdfReader(pdf_file)
                    
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                    
                    return text.strip()
                except Exception as e:
                    logger.error(f"PyPDF2 also failed: {e}")
            
            raise Exception("No PDF processing library available")
            
        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            raise ValueError(f"Failed to process PDF file: {str(e)}")
    
    async def _process_docx(self, file: UploadFile) -> str:
        """Extract text from DOCX file"""
        try:
            if not DocxDocument:
                raise Exception("python-docx library not available")
            
            content = await file.read()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                tmp_file.write(content)
                tmp_file.flush()
                
                try:
                    doc = DocxDocument(tmp_file.name)
                    text = ""
                    
                    for paragraph in doc.paragraphs:
                        text += paragraph.text + "\n"
                    
                    # Also extract text from tables
                    for table in doc.tables:
                        for row in table.rows:
                            for cell in row.cells:
                                text += cell.text + " "
                            text += "\n"
                    
                    # Clean up temporary file
                    os.unlink(tmp_file.name)
                    
                    return text.strip()
                    
                except Exception as e:
                    # Clean up temporary file on error
                    os.unlink(tmp_file.name)
                    raise e
            
        except Exception as e:
            logger.error(f"Error processing DOCX: {e}")
            raise ValueError(f"Failed to process DOCX file: {str(e)}")
    
    async def _process_txt(self, file: UploadFile) -> str:
        """Extract text from TXT file"""
        try:
            content = await file.read()
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    text = content.decode(encoding)
                    return text.strip()
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, try with error handling
            text = content.decode('utf-8', errors='replace')
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error processing TXT: {e}")
            raise ValueError(f"Failed to process TXT file: {str(e)}")
    
    def validate_file_type(self, filename: str) -> bool:
        """Validate if file type is supported"""
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_extension = os.path.splitext(filename)[1].lower()
        return file_extension in allowed_extensions