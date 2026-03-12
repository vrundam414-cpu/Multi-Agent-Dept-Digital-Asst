"""
Router Agent - Routes query to database or documents.
"""

import json
from typing import Dict, Any
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_router_prompt
from models.mistral_loader import get_model


class RouterAgent:
    """Route query to database or document search."""
    
    def __init__(self):
        """Initialize router agent."""
        self.model = get_model()
    
    def route_query(
        self,
        question: str,
        entities: Dict[str, Any],
        intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Route query to appropriate handler.
        
        Args:
            question: User's question
            entities: Extracted entities
            intent: Detected intent
            
        Returns:
            Dictionary with route decision and reasoning
        """
        question = clean_text(question)
        logger.info(f"Routing query: {question[:50]}...")
        
        entities_str = json.dumps(entities)
        intent_str = json.dumps(intent)
        
        prompt = get_router_prompt(question, entities_str, intent_str)
        
        try:
            response = self.model.generate(prompt, max_tokens=150)
            result = extract_json(response)
            
            if result and 'route' in result:
                route = result['route']
                if route not in ['database', 'documents']:
                    # Default based on confidence
                    logger.warning(f"Invalid route: {route}. Using default.")
                    result['route'] = self._default_route(question, intent)
                
                logger.info(f"Route decision: {result['route']}")
                return result
            
            # Fallback
            return {
                "route": self._default_route(question, intent),
                "confidence": 0.5,
                "reasoning": "Default routing"
            }
        
        except Exception as e:
            logger.error(f"Error routing query: {e}")
            return {
                "route": "documents",
                "confidence": 0.0,
                "reasoning": f"Error: {e}"
            }
    
    def _default_route(self, question: str, intent: Dict[str, Any]) -> str:
        """Default routing logic based on intent."""
        intent_type = intent.get('intent', 'other')
        
        if intent_type == 'student_data':
            return 'database'
        elif intent_type in ['knowledge', 'other']:
            return 'documents'
        
        # Check keywords
        keywords_db = ['cgpa', 'marks', 'grades', 'student', 'compare', 'statistics']
        keywords_doc = ['what', 'why', 'how', 'explain', 'concept', 'theory']
        
        question_lower = question.lower()
        
        for kw in keywords_db:
            if kw in question_lower:
                return 'database'
        
        for kw in keywords_doc:
            if kw in question_lower:
                return 'documents'
        
        return 'documents'  # Default to documents


def get_router_agent() -> RouterAgent:
    """Get router agent instance."""
    return RouterAgent()
