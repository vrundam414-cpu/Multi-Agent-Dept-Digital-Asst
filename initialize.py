"""
Initialization script for the LLM Student Assistant.
Loads student data and initializes RAG system.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import STUDENTS_CSV_PATH, PDF_DIR
from database.students_db.database import get_database, close_database
from rag.pdf_loader.loader import get_pdf_loader
from rag.text_chunker.chunker import get_chunker
from rag.embeddings.generator import get_embedding_generator
from rag.vector_store.faiss_store import get_vector_store
from utils.logger import logger
import numpy as np


def initialize_database():
    """Initialize student database."""
    logger.info("Initializing student database...")
    
    try:
        db = get_database()
        
        # Load student data from CSV
        if STUDENTS_CSV_PATH.exists():
            success = db.load_from_csv(str(STUDENTS_CSV_PATH))
            if success:
                logger.info("✓ Student data loaded successfully")
            else:
                logger.warning("Failed to load student data")
        else:
            logger.warning(f"Student CSV not found at {STUDENTS_CSV_PATH}")
        
        # Show statistics
        students = db.get_all_students()
        avg_cgpa = db.get_average_cgpa()
        
        logger.info(f"Total students: {len(students)}")
        logger.info(f"Average CGPA: {avg_cgpa:.2f}" if avg_cgpa else "N/A")
        
        return True
    
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        return False


def initialize_rag_system():
    """Initialize RAG system (PDF loading and embeddings)."""
    logger.info("Initializing RAG system...")
    
    try:
        # Load PDFs
        pdf_loader = get_pdf_loader()
        documents = pdf_loader.load_all_pdfs()
        
        if not documents:
            logger.warning(f"No PDFs found in {PDF_DIR}")
            return False
        
        logger.info(f"Loaded {len(documents)} documents")
        
        # Chunk documents
        chunker = get_chunker()
        chunks = chunker.chunk_documents(documents)
        
        logger.info(f"Created {len(chunks)} chunks")
        
        # Generate embeddings
        embeddings_gen = get_embedding_generator()
        
        if not chunks:
            logger.warning("No chunks to embed")
            return False
        
        # Extract chunk contents
        chunk_texts = [c['content'] for c in chunks]
        
        logger.info("Generating embeddings...")
        embeddings = embeddings_gen.encode(chunk_texts)
        
        if len(embeddings) == 0:
            logger.error("Failed to generate embeddings")
            return False
        
        logger.info(f"Generated embeddings for {len(embeddings)} chunks")
        
        # Store in vector database
        vector_store = get_vector_store()
        
        # Prepare metadata
        metadata = [
            {
                'id': c['id'],
                'doc_name': c['doc_name'],
                'content': c['content'],
                'length': c['length']
            }
            for c in chunks
        ]
        
        success = vector_store.add_embeddings(embeddings, metadata)
        
        if success:
            # Save to disk
            vector_store.save()
            logger.info("✓ Vector store initialized and saved")
            
            # Show stats
            stats = vector_store.get_stats()
            logger.info(f"Vector store stats: {stats}")
            return True
        else:
            logger.error("Failed to add embeddings to vector store")
            return False
    
    except Exception as e:
        logger.error(f"Error initializing RAG system: {e}")
        return False


def main():
    """Run initialization."""
    logger.info("=" * 60)
    logger.info("LLM Student Assistant - Initialization")
    logger.info("=" * 60)
    
    # Initialize database
    db_success = initialize_database()
    
    # Initialize RAG system
    rag_success = initialize_rag_system()
    
    # Summary
    logger.info("=" * 60)
    logger.info("Initialization Summary:")
    logger.info(f"  Database: {'✓' if db_success else '✗'}")
    logger.info(f"  RAG System: {'✓' if rag_success else '✗'}")
    logger.info("=" * 60)
    
    if db_success and rag_success:
        logger.info("✓ Initialization completed successfully!")
        return 0
    else:
        logger.warning("⚠ Initialization completed with warnings")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
