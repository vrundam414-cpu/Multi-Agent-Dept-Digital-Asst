"""
Mistral model loader and LLM interface.
"""

import torch
from typing import Optional
from config.settings import MODEL_ID, MAX_TOKENS, TEMPERATURE, TOP_P
from utils.logger import logger

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("transformers library not available. Install with: pip install transformers")


class MistralModelLoader:
    """
    Load and manage Mistral LLM model.
    """
    
    def __init__(
        self,
        model_id: str = MODEL_ID,
        device: str = "cpu",
        use_8bit: bool = False,
    ):
        """
        Initialize Mistral model loader.
        
        Args:
            model_id: HuggingFace model ID
            device: Device to use ('cpu' or 'cuda')
            use_8bit: Whether to use 8-bit quantization
        """
        self.model_id = model_id
        self.device = device if torch.cuda.is_available() else "cpu"
        self.use_8bit = use_8bit and self.device == "cuda"
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        
        if TRANSFORMERS_AVAILABLE:
            self._load_model()
        else:
            logger.error("Cannot load model: transformers library not installed")
    
    def _load_model(self):
        """Load the model and tokenizer."""
        try:
            logger.info(f"Loading model: {self.model_id} on device: {self.device}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)
            
            # Model loading options
            model_kwargs = {
                "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
                "device_map": "auto" if self.device == "cuda" else None,
            }
            
            if self.use_8bit:
                model_kwargs["load_in_8bit"] = True
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_id,
                trust_remote_code=True,
                **model_kwargs
            )
            
            # Create pipeline
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
            )
            
            logger.info("Model loaded successfully")
        
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model = None
            self.tokenizer = None
            self.pipeline = None
    
    def generate(
        self,
        prompt: str,
        max_tokens: int = MAX_TOKENS,
        temperature: float = TEMPERATURE,
        top_p: float = TOP_P,
    ) -> str:
        """
        Generate text using the model.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Top-p sampling parameter
            
        Returns:
            Generated text
        """
        if not self.pipeline:
            logger.warning("Model not loaded, returning empty response")
            return ""
        
        try:
            outputs = self.pipeline(
                prompt,
                max_length=max_tokens + len(self.tokenizer.encode(prompt)),
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                repetition_penalty=1.2,
            )
            
            generated_text = outputs[0]["generated_text"]
            # Remove the prompt from the generated text
            result = generated_text[len(prompt):].strip()
            return result
        
        except Exception as e:
            logger.error(f"Error during generation: {e}")
            return ""
    
    def encode(self, text: str) -> list:
        """
        Encode text to tokens.
        
        Args:
            text: Text to encode
            
        Returns:
            Token IDs
        """
        if not self.tokenizer:
            return []
        return self.tokenizer.encode(text)
    
    def decode(self, token_ids: list) -> str:
        """
        Decode tokens to text.
        
        Args:
            token_ids: Token IDs to decode
            
        Returns:
            Decoded text
        """
        if not self.tokenizer:
            return ""
        return self.tokenizer.decode(token_ids, skip_special_tokens=True)
    
    def clear_memory(self):
        """Clear model from memory."""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        logger.info("Model memory cleared")


# Global model instance
_model: Optional[MistralModelLoader] = None


def get_model(
    model_id: str = MODEL_ID,
    device: str = "cpu",
) -> MistralModelLoader:
    """
    Get or create global model instance.
    
    Args:
        model_id: HuggingFace model ID
        device: Device to use
        
    Returns:
        MistralModelLoader instance
    """
    global _model
    
    if _model is None:
        _model = MistralModelLoader(model_id=model_id, device=device)
    
    return _model


def unload_model():
    """Unload and clear the global model."""
    global _model
    if _model:
        _model.clear_memory()
        _model = None
