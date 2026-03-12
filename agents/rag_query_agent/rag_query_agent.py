"""
RAG Query Agent - Rewrites questions for better semantic search.
"""

import json
from typing import Dict, Any
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_rag_query_rewriting_prompt
from models.mistral_loader import get_model


class RAGQueryAgent:
    """Rewrite questions for better semantic search."""
    
    def __init__(self):
        """Initialize RAG query agent."""
        self.model = get_model()
    
    def rewrite_query(self, question: str, context: str = "") -> Dict[str, Any]:
        """
        Rewrite question for better semantic search.
        
        Args:
            question: Original question
            context: Optional context for rewriting
            
        Returns:
            Dictionary with rewritten queries and keywords
        """
        question = clean_text(question)
        logger.info(f"Rewriting query: {question[:50]}...")
        
        prompt = get_rag_query_rewriting_prompt(question, context)
        
        try:
            response = self.model.generate(prompt, max_tokens=200)
            result = extract_json(response)
            
            if result and 'rewritten_queries' in result:
                logger.info(f"Generated {len(result.get('rewritten_queries', []))} rewritten queries")
                return result
            
            # Fallback
            return {
                "rewritten_queries": [question],
                "keywords": self._extract_keywords(question)
            }
        
        except Exception as e:
            logger.error(f"Error rewriting query: {e}")
            return {
                "rewritten_queries": [question],
                "keywords": self._extract_keywords(question)
            }
    
    def _extract_keywords(self, text: str) -> list:
        """Extract keywords from text."""
        # Simple keyword extraction
        stop_words = {'the', 'a', 'an', 'and', 'or', 'is', 'are', 'was', 'were', 'in', 'on', 'at', 'to', 'for', 'of', 'by'}
        
        words = text.lower().split()
        keywords = [w.strip('.,!?;:') for w in words if w.lower() not in stop_words and len(w) > 3]
        
        return list(set(keywords))


def get_rag_query_agent() -> RAGQueryAgent:
    """Get RAG query agent instance."""
    return RAGQueryAgent()
