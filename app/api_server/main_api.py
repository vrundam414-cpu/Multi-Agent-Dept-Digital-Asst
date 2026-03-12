"""
FastAPI Backend for the LLM Student Assistant.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
from datetime import datetime

from orchestrator.agent_pipeline import get_pipeline
from utils.logger import logger, setup_logger

# Setup logging
api_logger = setup_logger("api")

# FastAPI app
app = FastAPI(
    title="LLM Student Assistant API",
    description="Multi-agent LLM system for student data and knowledge questions",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QuestionRequest(BaseModel):
    """Request model for question."""
    question: str
    show_pipeline: bool = False


class PipelineStep(BaseModel):
    """Single pipeline step."""
    step: str
    result: Dict[str, Any]


class QuestionResponse(BaseModel):
    """Response model for question processing."""
    question: str
    final_response: str
    execution_time: float
    steps: List[PipelineStep] = []
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str


# Initialize pipeline
@app.on_event("startup")
async def startup():
    """Initialize pipeline on startup."""
    api_logger.info("Starting LLM Student Assistant API")
    try:
        pipeline = get_pipeline()
        api_logger.info("Pipeline initialized successfully")
    except Exception as e:
        api_logger.error(f"Failed to initialize pipeline: {e}")
        raise


# Routes
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    api_logger.info("Health check requested")
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/api/question", response_model=QuestionResponse)
async def process_question(request: QuestionRequest):
    """
    Process a user question through the pipeline.
    
    Args:
        request: Question request
        
    Returns:
        Question response with answer and metadata
    """
    api_logger.info(f"Processing question: {request.question[:50]}...")
    
    try:
        pipeline = get_pipeline()
        result = pipeline.process_question(request.question)
        
        pipes = []
        if request.show_pipeline:
            pipes = [
                PipelineStep(step=s["step"], result=s.get("result", {}))
                for s in result.get("steps", [])
            ]
        
        response = QuestionResponse(
            question=request.question,
            final_response=result.get("final_response", ""),
            execution_time=result.get("execution_time", 0),
            steps=pipes,
            error=result.get("error")
        )
        
        api_logger.info(f"Question processed successfully in {response.execution_time:.2f}s")
        return response
    
    except Exception as e:
        api_logger.error(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/batch-questions")
async def batch_process_questions(questions: List[str]):
    """
    Process multiple questions in batch.
    
    Args:
        questions: List of questions
        
    Returns:
        List of responses
    """
    api_logger.info(f"Batch processing {len(questions)} questions")
    
    try:
        pipeline = get_pipeline()
        results = []
        
        for question in questions:
            result = pipeline.process_question(question)
            results.append({
                "question": question,
                "response": result.get("final_response"),
                "execution_time": result.get("execution_time")
            })
        
        api_logger.info(f"Batch processing completed")
        return {"results": results, "total": len(results)}
    
    except Exception as e:
        api_logger.error(f"Error in batch processing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/info")
async def get_info():
    """Get system information."""
    return {
        "name": "LLM Student Assistant",
        "version": "1.0.0",
        "description": "Multi-agent LLM system",
        "endpoints": {
            "/health": "Health check",
            "/api/question": "Process single question",
            "/api/batch-questions": "Process multiple questions",
            "/api/info": "System information"
        }
    }


# Run with: uvicorn app.api_server.main_api:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
