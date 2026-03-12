"""
Retrieval Agent - Executes SQL queries on the database.
"""

import json
from typing import Dict, Any, List
from utils.logger import logger
from database.students_db.database import get_database


class RetrievalAgent:
    """Execute SQL queries on student database."""
    
    def __init__(self):
        """Initialize retrieval agent."""
        self.db = get_database()
    
    def retrieve_data(self, query: str) -> Dict[str, Any]:
        """
        Execute SQL query and retrieve data.
        
        Args:
            query: SQL query to execute
            
        Returns:
            Dictionary with results and metadata
        """
        logger.info(f"Executing query: {query[:80]}...")
        
        try:
            results = self.db.execute_query(query)
            
            logger.info(f"Retrieved {len(results)} rows")
            
            return {
                "data": results,
                "count": len(results),
                "status": "success"
            }
        
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {
                "data": [],
                "count": 0,
                "status": "error",
                "error": str(e)
            }
    
    def get_student_by_name(self, name: str) -> Dict[str, Any]:
        """Get student by name."""
        logger.info(f"Retrieving student: {name}")
        
        try:
            student = self.db.get_student_by_name(name)
            
            if student:
                return {
                    "data": [student],
                    "count": 1,
                    "status": "success"
                }
            
            return {
                "data": [],
                "count": 0,
                "status": "not_found"
            }
        
        except Exception as e:
            logger.error(f"Error retrieving student: {e}")
            return {
                "data": [],
                "count": 0,
                "status": "error",
                "error": str(e)
            }
    
    def get_top_students(self, limit: int = 10) -> Dict[str, Any]:
        """Get top students by CGPA."""
        logger.info(f"Retrieving top {limit} students")
        
        try:
            students = self.db.get_top_students(limit)
            
            return {
                "data": students,
                "count": len(students),
                "status": "success"
            }
        
        except Exception as e:
            logger.error(f"Error retrieving top students: {e}")
            return {
                "data": [],
                "count": 0,
                "status": "error",
                "error": str(e)
            }


def get_retrieval_agent() -> RetrievalAgent:
    """Get retrieval agent instance."""
    return RetrievalAgent()
