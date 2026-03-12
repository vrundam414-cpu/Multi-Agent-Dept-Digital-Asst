"""
SQL Agent - Converts natural language to SQL queries.
"""

import json
import re
from typing import Dict, Any
from utils.logger import logger
from utils.helpers import extract_json, clean_text, sanitize_sql
from prompts.prompt_templates import get_sql_generation_prompt
from models.mistral_loader import get_model


class SQLAgent:
    """Generate SQL queries from natural language questions."""
    
    def __init__(self):
        """Initialize SQL agent."""
        self.model = get_model()
    
    def generate_sql(
        self,
        question: str,
        entities: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate SQL query for the question.
        
        Args:
            question: User's question
            entities: Extracted entities
            
        Returns:
            Dictionary with SQL query and explanation
        """
        question = clean_text(question)
        logger.info(f"Generating SQL for: {question[:50]}...")
        
        entities_str = json.dumps(entities)
        prompt = get_sql_generation_prompt(question, entities_str)
        
        try:
            response = self.model.generate(prompt, max_tokens=200)
            result = extract_json(response)
            
            if result and 'query' in result:
                query = result['query']
                # Sanitize query
                query = sanitize_sql(query)
                result['query'] = query
                logger.info(f"Generated SQL: {query[:80]}...")
                return result
            
            # Fallback - try to extract SQL from response
            return self._fallback_sql(question, entities)
        
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            return self._fallback_sql(question, entities)
    
    def _fallback_sql(self, question: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback SQL generation based on keywords."""
        question_lower = question.lower()
        
        # Check for specific query types
        if 'top' in question_lower or 'highest' in question_lower:
            return {
                "query": "SELECT * FROM students ORDER BY cgpa DESC LIMIT 10",
                "explanation": "Get top 10 students by CGPA"
            }
        
        if 'average' in question_lower or 'mean' in question_lower:
            return {
                "query": "SELECT AVG(cgpa) as average_cgpa FROM students",
                "explanation": "Get average CGPA"
            }
        
        if 'compare' in question_lower or 'vs' in question_lower:
            return {
                "query": "SELECT name, cgpa FROM students ORDER BY cgpa DESC",
                "explanation": "Get all students for comparison"
            }
        
        # Default query
        return {
            "query": "SELECT * FROM students",
            "explanation": "Get all students"
        }


def get_sql_agent() -> SQLAgent:
    """Get SQL agent instance."""
    return SQLAgent()
