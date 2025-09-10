import PyPDF2
import docx
import pandas as pd
import io
import base64
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles document processing for different file types"""
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise ValueError(f"Failed to process PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(io.BytesIO(file_content))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise ValueError(f"Failed to process DOCX: {str(e)}")
    
    @staticmethod
    def extract_text_from_txt(file_content: bytes) -> str:
        """Extract text from TXT file"""
        try:
            return file_content.decode('utf-8').strip()
        except UnicodeDecodeError:
            try:
                return file_content.decode('latin-1').strip()
            except Exception as e:
                logger.error(f"Error extracting text from TXT: {e}")
                raise ValueError(f"Failed to process TXT: {str(e)}")
    
    @staticmethod
    def extract_text_from_excel(file_content: bytes) -> str:
        """Extract text from Excel file"""
        try:
            df = pd.read_excel(io.BytesIO(file_content))
            return df.to_string(index=False)
        except Exception as e:
            logger.error(f"Error extracting text from Excel: {e}")
            raise ValueError(f"Failed to process Excel: {str(e)}")
    
    @classmethod
    def process_document(cls, file_content: str, file_type: str, filename: str) -> Dict[str, Any]:
        """Process document based on file type"""
        try:
            # Decode base64 content if needed
            if file_content.startswith('data:'):
                # Handle data URLs
                header, encoded = file_content.split(',', 1)
                content_bytes = base64.b64decode(encoded)
            else:
                try:
                    content_bytes = base64.b64decode(file_content)
                except:
                    # If not base64, treat as plain text
                    content_bytes = file_content.encode('utf-8')
            
            # Extract text based on file type
            file_type = file_type.lower()
            if file_type == 'pdf':
                text = cls.extract_text_from_pdf(content_bytes)
            elif file_type in ['docx', 'doc']:
                text = cls.extract_text_from_docx(content_bytes)
            elif file_type == 'txt':
                text = cls.extract_text_from_txt(content_bytes)
            elif file_type in ['xlsx', 'xls']:
                text = cls.extract_text_from_excel(content_bytes)
            else:
                # Fallback to treating as plain text
                text = file_content if isinstance(file_content, str) else content_bytes.decode('utf-8', errors='ignore')
            
            return {
                'text': text,
                'filename': filename,
                'file_type': file_type,
                'character_count': len(text),
                'word_count': len(text.split()),
            }
        
        except Exception as e:
            logger.error(f"Error processing document {filename}: {e}")
            raise ValueError(f"Failed to process document: {str(e)}")

class TextProcessor:
    """Handles text processing utilities"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = ' '.join(text.split())
        return text.strip()
    
    @staticmethod
    def split_text_into_sentences(text: str) -> list:
        """Split text into sentences"""
        import re
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    @staticmethod
    def calculate_reading_time(text: str, wpm: int = 200) -> float:
        """Calculate estimated reading time in minutes"""
        word_count = len(text.split())
        return round(word_count / wpm, 1)
    
    @staticmethod
    def extract_keywords(text: str, max_keywords: int = 10) -> list:
        """Extract keywords from text (simple implementation)"""
        import re
        from collections import Counter
        
        # Simple keyword extraction
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # Filter out common words
        stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been', 'be', 'have', 'has', 'had', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'a', 'an', 'they', 'them', 'their', 'there', 'then', 'than', 'when', 'where', 'why', 'how', 'what', 'who', 'which', 'whose', 'whom'}
        
        filtered_words = [word for word in words if word not in stop_words]
        
        # Get most common words
        word_counts = Counter(filtered_words)
        return [word for word, count in word_counts.most_common(max_keywords)]