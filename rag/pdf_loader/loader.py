"""
PDF document loader for RAG pipeline.
"""

import os
from typing import List, Dict, Any
from pathlib import Path
from config.settings import PDF_DIR
from utils.logger import logger

try:
    from PyPDF2 import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False
    logger.warning("PyPDF2 not available. Install with: pip install PyPDF2")


class PDFLoader:
    """Load and extract text from PDF documents."""
    
    def __init__(self, pdf_directory: str = str(PDF_DIR)):
        """
        Initialize PDF loader.
        
        Args:
            pdf_directory: Directory containing PDF files
        """
        self.pdf_directory = Path(pdf_directory)
        self.pdf_directory.mkdir(exist_ok=True)
    
    def load_single_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Load a single PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dict with 'filename', 'content', and 'metadata'
        """
        if not PYPDF_AVAILABLE:
            logger.error("PyPDF2 not available")
            return {"filename": "", "content": "", "metadata": {}}
        
        try:
            pdf_file = Path(pdf_path)
            if not pdf_file.exists():
                logger.warning(f"PDF file not found: {pdf_path}")
                return {"filename": "", "content": "", "metadata": {}}
            
            reader = PdfReader(pdf_path)
            num_pages = len(reader.pages)
            
            # Extract text from all pages
            text_content = []
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    text_content.append(text)
            
            full_text = "\n".join(text_content)
            
            logger.info(f"Loaded PDF: {pdf_file.name} ({num_pages} pages)")
            
            return {
                "filename": pdf_file.name,
                "content": full_text,
                "metadata": {
                    "path": str(pdf_path),
                    "num_pages": num_pages,
                    "file_size": pdf_file.stat().st_size,
                }
            }
        
        except Exception as e:
            logger.error(f"Failed to load PDF {pdf_path}: {e}")
            return {"filename": "", "content": "", "metadata": {}}
    
    def load_all_pdfs(self) -> List[Dict[str, Any]]:
        """
        Load all PDF files from directory.
        
        Returns:
            List of document dictionaries
        """
        documents = []
        
        if not self.pdf_directory.exists():
            logger.warning(f"PDF directory not found: {self.pdf_directory}")
            return documents
        
        pdf_files = list(self.pdf_directory.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files in {self.pdf_directory}")
        
        for pdf_file in pdf_files:
            doc = self.load_single_pdf(str(pdf_file))
            if doc["content"]:
                documents.append(doc)
        
        logger.info(f"Successfully loaded {len(documents)} documents")
        return documents
    
    def get_pdf_files(self) -> List[str]:
        """
        Get list of PDF file paths in directory.
        
        Returns:
            List of PDF file paths
        """
        if not self.pdf_directory.exists():
            return []
        
        return [str(f) for f in self.pdf_directory.glob("*.pdf")]


# Global PDF loader instance
_loader: PDFLoader = None


def get_pdf_loader(pdf_directory: str = str(PDF_DIR)) -> PDFLoader:
    """
    Get or create global PDF loader instance.
    
    Args:
        pdf_directory: PDF directory path
        
    Returns:
        PDFLoader instance
    """
    global _loader
    
    if _loader is None:
        _loader = PDFLoader(pdf_directory)
    
    return _loader
