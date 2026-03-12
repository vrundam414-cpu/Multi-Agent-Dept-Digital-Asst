"""
Context Agent - Builds context from retrieved document chunks.
"""

import json
from typing import Dict, Any, List
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_context_building_prompt
from models.mistral_loader import get_model


class ContextAgent:
    """Build coherent context from document chunks."""
    
    def __init__(self):
        """Initialize context agent."""
        self.model = get_model()
    
    def build_context(
        self,
        question: str,
        chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Build coherent context from chunks.
        
        Args:
            question: Original question
            chunks: List of retrieved chunks
            
        Returns:
            Dictionary with built context and metadata
        """
        question = clean_text(question)
        logger.info(f"Building context from {len(chunks)} chunks")
        
        if not chunks:
            return {
                "context": "",
                "sources": [],
                "completeness": "low",
                "chunk_count": 0
            }
        
        # Combine chunks
        combined_text = "\n\n".join([
            f"[From {c.get('doc_name', 'unknown')}]\n{c.get('content', '')}"
            for c in chunks
        ])
        
        # Extract unique sources
        sources = list(set([c.get('doc_name', 'unknown') for c in chunks]))
        
        logger.info(f"Built context from {len(sources)} unique sources")
        
        return {
            "context": combined_text,
            "sources": sources,
            "completeness": self._estimate_completeness(chunks),
            "chunk_count": len(chunks),
            "total_length": len(combined_text)
        }
    
    def _estimate_completeness(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Estimate how complete/relevant the context is.
        
        Args:
            chunks: Retrieved chunks
            
        Returns:
            Completeness level: 'high', 'medium', or 'low'
        """
        if not chunks:
            return "low"
        
        # Calculate average similarity
        similarities = [c.get('similarity', 0) for c in chunks]
        avg_similarity = sum(similarities) / len(similarities) if similarities else 0
        
        # Estimate based on similarity scores
        if avg_similarity >= 0.8:
            return "high"
        elif avg_similarity >= 0.6:
            return "medium"
        else:
            return "low"


def get_context_agent() -> ContextAgent:
    """Get context agent instance."""
    return ContextAgent()
