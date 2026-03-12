"""
Quick start and example usage for the LLM Student Assistant.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator.agent_pipeline import get_pipeline
from database.students_db.database import get_database
from utils.logger import logger


def example_student_data_query():
    """Example: Query student data."""
    logger.info("=" * 60)
    logger.info("Example 1: Student Data Query")
    logger.info("=" * 60)
    
    pipeline = get_pipeline()
    
    question = "Who are the top 3 students by CGPA?"
    logger.info(f"Question: {question}")
    
    result = pipeline.process_question(question)
    
    print("\nResponse:")
    print(result['final_response'])
    print(f"\nExecution time: {result['execution_time']:.2f}s")


def example_knowledge_query():
    """Example: Query knowledge from documents."""
    logger.info("=" * 60)
    logger.info("Example 2: Knowledge Query")
    logger.info("=" * 60)
    
    pipeline = get_pipeline()
    
    question = "What is machine learning and how does it work?"
    logger.info(f"Question: {question}")
    
    result = pipeline.process_question(question)
    
    print("\nResponse:")
    print(result['final_response'])
    print(f"\nExecution time: {result['execution_time']:.2f}s")


def example_database_operations():
    """Example: Direct database operations."""
    logger.info("=" * 60)
    logger.info("Example 3: Database Operations")
    logger.info("=" * 60)
    
    db = get_database()
    
    # Get all students
    all_students = db.get_all_students()
    logger.info(f"Total students: {len(all_students)}")
    
    # Get average CGPA
    avg_cgpa = db.get_average_cgpa()
    logger.info(f"Average CGPA: {avg_cgpa:.2f}")
    
    # Get specific student
    alice = db.get_student_by_name("Alice Johnson")
    if alice:
        logger.info(f"Found: {alice['name']} - CGPA: {alice['cgpa']}")
    
    # Get top students
    top_students = db.get_top_students(5)
    logger.info(f"Top 5 students:")
    for i, student in enumerate(top_students, 1):
        logger.info(f"  {i}. {student['name']} - {student['cgpa']}")


def example_comparison_query():
    """Example: Student comparison query."""
    logger.info("=" * 60)
    logger.info("Example 4: Student Comparison")
    logger.info("=" * 60)
    
    pipeline = get_pipeline()
    
    question = "Compare Alice Johnson and Bob Smith. Who performs better?"
    logger.info(f"Question: {question}")
    
    result = pipeline.process_question(question)
    
    print("\nResponse:")
    print(result['final_response'])
    print(f"\nExecution time: {result['execution_time']:.2f}s")


def example_statistics_query():
    """Example: Statistics query."""
    logger.info("=" * 60)
    logger.info("Example 5: Statistics Query")
    logger.info("=" * 60)
    
    pipeline = get_pipeline()
    
    question = "What percentage of students have excellent performance (CGPA >= 3.8)?"
    logger.info(f"Question: {question}")
    
    result = pipeline.process_question(question)
    
    print("\nResponse:")
    print(result['final_response'])
    print(f"\nExecution time: {result['execution_time']:.2f}s")


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("LLM Student Assistant - Usage Examples")
    print("=" * 60 + "\n")
    
    try:
        # Example 1: Database operations
        example_database_operations()
        
        # Note: Examples 2-5 need the LLM model to be available
        # Uncomment to run if model is installed
        
        # print("\n")
        # example_student_data_query()
        # 
        # print("\n")
        # example_comparison_query()
        # 
        # print("\n")
        # example_statistics_query()
        # 
        # print("\n")
        # example_knowledge_query()
        
        print("\n" + "=" * 60)
        print("Examples completed!")
        print("=" * 60)
    
    except Exception as e:
        logger.error(f"Error running examples: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
