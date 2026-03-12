"""
Explanation Agent - Generates final conversational response.
"""

from typing import Dict, Any
from utils.logger import logger
from utils.helpers import clean_text, truncate_text
from prompts.prompt_templates import get_explanation_prompt
from models.mistral_loader import get_model


class ExplanationAgent:
    """Generate natural language explanation of results."""
    
    def __init__(self):
        """Initialize explanation agent."""
        self.model = get_model()
    
    def generate_response(
        self,
        question: str,
        analysis: Dict[str, Any],
        data: Dict[str, Any] = None,
        context: str = ""
    ) -> str:
        """
        Generate final conversational response.
        
        Args:
            question: Original question
            analysis: Analysis results
            data: Retrieved data
            context: Retrieved context
            
        Returns:
            Final response string
        """
        question = clean_text(question)
        logger.info(f"Generating explanation for: {question[:50]}...")
        
        try:
            # Prepare context
            analysis_str = str(analysis)
            data_str = str(data) if data else ""
            context_str = truncate_text(context, 2000) if context else ""
            
            prompt = get_explanation_prompt(
                question,
                analysis_str,
                data_str,
                context_str
            )
            
            response = self.model.generate(prompt, max_tokens=500)
            
            logger.info("Response generated successfully")
            return response.strip()
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"I encountered an error while generating the response: {e}"
    
    def format_response(self, response: str, max_length: int = None) -> str:
        """
        Format response for display.
        
        Args:
            response: Response text
            max_length: Maximum response length
            
        Returns:
            Formatted response
        """
        response = response.strip()
        
        if max_length:
            response = truncate_text(response, max_length)
        
        return response


def get_explanation_agent() -> ExplanationAgent:
    """Get explanation agent instance."""
    return ExplanationAgent()
