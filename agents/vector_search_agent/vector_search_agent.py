"""
Vector Search Agent - Searches document embeddings.
"""

import numpy as np
from typing import Dict, Any, List
from utils.logger import logger
from rag.embeddings.generator import get_embedding_generator
from rag.vector_store.faiss_store import get_vector_store


class VectorSearchAgent:
    """Search for relevant documents using vector similarity."""
    
    def __init__(self):
        """Initialize vector search agent."""
        self.embeddings = get_embedding_generator()
        self.vector_store = get_vector_store()
    
    def search_documents(
        self,
        query: str,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Search documents for relevant chunks.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            Dictionary with search results
        """
        logger.info(f"Searching documents for: {query[:50]}...")
        
        try:
            # Generate query embedding
            query_embedding = self.embeddings.encode(query)
            
            if len(query_embedding) == 0:
                logger.warning("Failed to generate query embedding")
                return {
                    "chunks": [],
                    "total_retrieved": 0,
                    "status": "error"
                }
            
            # Search vector store
            results = self.vector_store.search(query_embedding[0], k=top_k)
            
            logger.info(f"Found {len(results)} relevant chunks")
            
            return {
                "chunks": results,
                "total_retrieved": len(results),
                "query": query,
                "status": "success" if results else "no_results"
            }
        
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return {
                "chunks": [],
                "total_retrieved": 0,
                "status": "error",
                "error": str(e)
            }
    
    def search_multiple_queries(
        self,
        queries: List[str],
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Search with multiple queries and combine results.
        
        Args:
            queries: List of queries
            top_k: Number of results per query
            
        Returns:
            Dictionary with combined results
        """
        logger.info(f"Searching with {len(queries)} queries")
        
        all_results = []
        seen_chunks = set()
        
        for query in queries:
            search_result = self.search_documents(query, top_k)
            
            for chunk in search_result.get('chunks', []):
                chunk_id = (chunk.get('doc_name'), chunk.get('id'))
                if chunk_id not in seen_chunks:
                    seen_chunks.add(chunk_id)
                    all_results.append(chunk)
        
        # Sort by similarity
        all_results.sort(key=lambda x: x.get('similarity', 0), reverse=True)
        
        return {
            "chunks": all_results[:top_k],
            "total_retrieved": len(all_results),
            "queries_used": len(queries),
            "status": "success"
        }


def get_vector_search_agent() -> VectorSearchAgent:
    """Get vector search agent instance."""
    return VectorSearchAgent()
