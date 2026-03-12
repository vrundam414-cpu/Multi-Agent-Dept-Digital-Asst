"""
Entity Extraction Agent - Extracts entities like student names from questions.
"""

import json
from typing import Dict, Any, List
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_entity_extraction_prompt
from models.mistral_loader import get_model


class EntityAgent:
    """Extract entities from user question."""
    
    def __init__(self):
        """Initialize entity agent."""
        self.model = get_model()
    
    def extract_entities(self, question: str) -> Dict[str, Any]:
        """
        Extract entities from question.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with extracted entities
        """
        question = clean_text(question)
        logger.info(f"Extracting entities from: {question[:50]}...")
        
        prompt = get_entity_extraction_prompt(question)
        
        try:
            response = self.model.generate(prompt, max_tokens=200)
            result = extract_json(response)
            
            if result and 'entities' in result:
                logger.info(f"Extracted {result.get('count', 0)} entities")
                return result
            
            # Fallback
            return {
                "entities": {
                    "student_names": [],
                    "metrics": [],
                    "time_periods": [],
                    "other": []
                },
                "count": 0
            }
        
        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            return {
                "entities": {
                    "student_names": [],
                    "metrics": [],
                    "time_periods": [],
                    "other": []
                },
                "count": 0
            }


def get_entity_agent() -> EntityAgent:
    """Get entity agent instance."""
    return EntityAgent()
