#!/usr/bin/env python
"""
Test script for validating the LLM Student Assistant setup.
Run this after initialization to ensure everything is working.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import setup_logger
from config.settings import (
    DATABASE_PATH, STUDENTS_CSV_PATH, PDF_DIR,
    VECTOR_DB_PATH
)

logger = setup_logger("test")


def test_imports():
    """Test if all imports work."""
    logger.info("Testing imports...")
    
    try:
        from config.settings import settings
        from database.students_db.database import get_database
        from rag.pdf_loader.loader import get_pdf_loader
        from rag.embeddings.generator import get_embedding_generator
        from rag.vector_store.faiss_store import get_vector_store
        from agents.intent_agent.intent_agent import get_intent_agent
        from orchestrator.agent_pipeline import get_pipeline
        
        logger.info("✓ All imports successful")
        return True
    
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_database():
    """Test database connection."""
    logger.info("Testing database...")
    
    try:
        from database.students_db.database import get_database
        
        db = get_database()
        students = db.get_all_students()
        avg_cgpa = db.get_average_cgpa()
        
        logger.info(f"✓ Database OK - {len(students)} students, avg CGPA: {avg_cgpa:.2f}")
        return True
    
    except Exception as e:
        logger.error(f"✗ Database test failed: {e}")
        return False


def test_files():
    """Test if required files exist."""
    logger.info("Testing file structure...")
    
    checks = [
        ("Database", DATABASE_PATH.exists()),
        ("Student CSV", STUDENTS_CSV_PATH.exists()),
        ("PDF Directory", PDF_DIR.exists()),
    ]
    
    all_ok = True
    for name, exists in checks:
        if exists:
            logger.info(f"✓ {name} found")
        else:
            logger.warning(f"⚠ {name} not found at {DATABASE_PATH}")
            all_ok = False
    
    return all_ok


def test_config():
    """Test configuration."""
    logger.info("Testing configuration...")
    
    try:
        from config.settings import (
            MODEL_ID, CHUNK_SIZE, EMBEDDING_DIM,
            API_PORT, LOG_LEVEL
        )
        
        logger.info(f"✓ Configuration loaded")
        logger.info(f"  - Model: {MODEL_ID}")
        logger.info(f"  - Chunk size: {CHUNK_SIZE}")
        logger.info(f"  - Embedding dim: {EMBEDDING_DIM}")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Configuration test failed: {e}")
        return False


def test_vector_store():
    """Test vector store."""
    logger.info("Testing vector store...")
    
    try:
        from rag.vector_store.faiss_store import get_vector_store
        
        vector_store = get_vector_store()
        stats = vector_store.get_stats()
        
        logger.info(f"✓ Vector store OK - {stats['num_vectors']} vectors")
        return True
    
    except Exception as e:
        logger.warning(f"⚠ Vector store not fully initialized: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("LLM Student Assistant - System Test")
    logger.info("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Files", test_files),
        ("Database", test_database),
        ("Vector Store", test_vector_store),
    ]
    
    results = []
    for name, test_func in tests:
        logger.info("")
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"✗ {name} test error: {e}")
            results.append((name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("Test Summary:")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✓ All tests passed! System is ready to use.")
        return 0
    else:
        logger.warning(f"\n⚠ {total - passed} test(s) failed. See above for details.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
