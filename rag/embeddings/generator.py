"""
Embeddings generation for RAG pipeline.
"""

import numpy as np
from typing import List, Union
from config.settings import EMBEDDING_MODEL, EMBEDDING_DIM
from utils.logger import logger

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not available. Install with: pip install sentence-transformers")


class EmbeddingGenerator:
    """Generate embeddings for text using sentence-transformers."""
    
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        """
        Initialize embedding generator.
        
        Args:
            model_name: HuggingFace sentence-transformers model name
        """
        self.model_name = model_name
        self.model = None
        self.embedding_dim = EMBEDDING_DIM
        
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            self._load_model()
        else:
            logger.error("sentence-transformers not available")
    
    def _load_model(self):
        """Load the sentence-transformers model."""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            self.model = None
    
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Encode text(s) to embeddings.
        
        Args:
            texts: Single text or list of texts
            
        Returns:
            Embedding vectors as numpy array
        """
        if not self.model:
            logger.error("Embedding model not loaded")
            return np.array([])
        
        try:
            # Convert single string to list
            if isinstance(texts, str):
                texts = [texts]
            
            # Generate embeddings
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            
            logger.debug(f"Generated embeddings for {len(texts)} text(s)")
            return embeddings
        
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return np.array([])
    
    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        if len(embedding1) == 0 or len(embedding2) == 0:
            return 0.0
        
        # Normalize embeddings
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        embedding1_normalized = embedding1 / norm1
        embedding2_normalized = embedding2 / norm2
        
        # Cosine similarity
        similarity = np.dot(embedding1_normalized, embedding2_normalized)
        return float(similarity)


# Global embedding generator instance
_generator: EmbeddingGenerator = None


def get_embedding_generator(model_name: str = EMBEDDING_MODEL) -> EmbeddingGenerator:
    """
    Get or create global embedding generator instance.
    
    Args:
        model_name: Model name
        
    Returns:
        EmbeddingGenerator instance
    """
    global _generator
    
    if _generator is None:
        _generator = EmbeddingGenerator(model_name)
    
    return _generator
