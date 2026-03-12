"""
Intent Detection Agent - Detects user's intent from their question.
"""

import json
from typing import Dict, Any
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_intent_detection_prompt
from models.mistral_loader import get_model


class IntentAgent:
    """Detect user's intent: student_data, knowledge, analysis, or other."""
    
    def __init__(self):
        """Initialize intent agent."""
        self.model = get_model()
    
    def detect_intent(self, question: str) -> Dict[str, Any]:
        """
        Detect user's intent.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with intent, confidence, and explanation
        """
        question = clean_text(question)
        logger.info(f"Detecting intent for: {question[:50]}...")
        
        prompt = get_intent_detection_prompt(question)
        
        try:
            response = self.model.generate(prompt, max_tokens=150)
            result = extract_json(response)
            
            if result and 'intent' in result:
                logger.info(f"Intent detected: {result['intent']}")
                return result
            
            # Fallback
            return {
                "intent": "other",
                "confidence": 0.5,
                "explanation": "Default fallback"
            }
        
        except Exception as e:
            logger.error(f"Error detecting intent: {e}")
            return {
                "intent": "other",
                "confidence": 0.0,
                "explanation": f"Error: {e}"
            }


def get_intent_agent() -> IntentAgent:
    """Get intent agent instance."""
    return IntentAgent()
