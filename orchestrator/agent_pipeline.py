"""
Agent Pipeline Orchestrator - Manages the complete multi-agent pipeline.
"""

import json
import time
from typing import Dict, Any
from utils.logger import logger

from agents.intent_agent.intent_agent import get_intent_agent
from agents.entity_agent.entity_agent import get_entity_agent
from agents.router_agent.router_agent import get_router_agent
from agents.sql_agent.sql_agent import get_sql_agent
from agents.retrieval_agent.retrieval_agent import get_retrieval_agent
from agents.rag_query_agent.rag_query_agent import get_rag_query_agent
from agents.vector_search_agent.vector_search_agent import get_vector_search_agent
from agents.context_agent.context_agent import get_context_agent
from agents.analysis_agent.analysis_agent import get_analysis_agent
from agents.explanation_agent.explanation_agent import get_explanation_agent


class AgentPipeline:
    """Main pipeline orchestrator for multi-agent system."""
    
    def __init__(self):
        """Initialize all agents."""
        logger.info("Initializing Agent Pipeline")
        
        self.intent_agent = get_intent_agent()
        self.entity_agent = get_entity_agent()
        self.router_agent = get_router_agent()
        self.sql_agent = get_sql_agent()
        self.retrieval_agent = get_retrieval_agent()
        self.rag_query_agent = get_rag_query_agent()
        self.vector_search_agent = get_vector_search_agent()
        self.context_agent = get_context_agent()
        self.analysis_agent = get_analysis_agent()
        self.explanation_agent = get_explanation_agent()
        
        logger.info("All agents initialized")
    
    def process_question(self, question: str) -> Dict[str, Any]:
        """
        Process a user question through the entire pipeline.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with final response and pipeline metadata
        """
        start_time = time.time()
        logger.info(f"Processing question: {question}")
        
        pipeline_state = {
            "question": question,
            "steps": [],
            "final_response": "",
            "error": None,
            "execution_time": 0
        }
        
        try:
            # Step 1: Detect Intent
            logger.info("Step 1: Intent Detection")
            intent_result = self.intent_agent.detect_intent(question)
            pipeline_state["steps"].append({
                "step": "intent_detection",
                "result": intent_result
            })
            
            # Step 2: Extract Entities
            logger.info("Step 2: Entity Extraction")
            entities_result = self.entity_agent.extract_entities(question)
            pipeline_state["steps"].append({
                "step": "entity_extraction",
                "result": entities_result
            })
            
            # Step 3: Route Query
            logger.info("Step 3: Query Routing")
            router_result = self.router_agent.route_query(
                question,
                entities_result,
                intent_result
            )
            pipeline_state["steps"].append({
                "step": "routing",
                "result": router_result
            })
            
            route = router_result.get("route", "documents")
            
            # Step 4a: Database Route
            if route == "database":
                logger.info("Route: DATABASE")
                
                # Generate SQL
                logger.info("Step 4a: SQL Generation")
                sql_result = self.sql_agent.generate_sql(question, entities_result)
                pipeline_state["steps"].append({
                    "step": "sql_generation",
                    "result": {"query": sql_result.get("query")}
                })
                
                # Execute Query
                logger.info("Step 4b: Data Retrieval")
                retrieval_result = self.retrieval_agent.retrieve_data(sql_result.get("query", ""))
                pipeline_state["steps"].append({
                    "step": "data_retrieval",
                    "result": {"count": retrieval_result.get("count")}
                })
                
                retrieved_data = retrieval_result.get("data", [])
            
            # Step 4b: Document Route
            else:
                logger.info("Route: DOCUMENTS")
                
                # Rewrite Query
                logger.info("Step 4a: Query Rewriting")
                rewrite_result = self.rag_query_agent.rewrite_query(question)
                pipeline_state["steps"].append({
                    "step": "query_rewriting",
                    "result": {
                        "num_queries": len(rewrite_result.get("rewritten_queries", []))
                    }
                })
                
                # Vector Search
                logger.info("Step 4b: Vector Search")
                search_result = self.vector_search_agent.search_multiple_queries(
                    rewrite_result.get("rewritten_queries", [question])
                )
                pipeline_state["steps"].append({
                    "step": "vector_search",
                    "result": {"chunks_retrieved": search_result.get("total_retrieved")}
                })
                
                # Build Context
                logger.info("Step 4c: Context Building")
                context_result = self.context_agent.build_context(
                    question,
                    search_result.get("chunks", [])
                )
                pipeline_state["steps"].append({
                    "step": "context_building",
                    "result": {"sources": context_result.get("sources", [])}
                })
                
                retrieved_data = {
                    "context": context_result.get("context", ""),
                    "sources": context_result.get("sources", [])
                }
            
            # Step 5: Analysis
            logger.info("Step 5: Analysis")
            analysis_result = self.analysis_agent.analyze(
                question,
                retrieved_data,
                ""
            )
            pipeline_state["steps"].append({
                "step": "analysis",
                "result": {"has_analysis": bool(analysis_result.get("analysis"))}
            })
            
            # Step 6: Generate Explanation
            logger.info("Step 6: Response Generation")
            response = self.explanation_agent.generate_response(
                question,
                analysis_result,
                retrieved_data
            )
            pipeline_state["steps"].append({
                "step": "explanation",
                "result": {"response_length": len(response)}
            })
            
            pipeline_state["final_response"] = response
            
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            pipeline_state["error"] = str(e)
            pipeline_state["final_response"] = f"Error processing question: {e}"
        
        pipeline_state["execution_time"] = time.time() - start_time
        logger.info(f"Pipeline completed in {pipeline_state['execution_time']:.2f} seconds")
        
        return pipeline_state


def get_pipeline() -> AgentPipeline:
    """Get pipeline instance."""
    return AgentPipeline()
