"""
Analysis Agent - Performs reasoning and analysis on retrieved data.
"""

import json
from typing import Dict, Any, List
from utils.logger import logger
from utils.helpers import extract_json, clean_text
from prompts.prompt_templates import get_analysis_prompt
from models.mistral_loader import get_model


class AnalysisAgent:
    """Perform analysis and reasoning on data."""
    
    def __init__(self):
        """Initialize analysis agent."""
        self.model = get_model()
    
    def analyze(
        self,
        question: str,
        data: Dict[str, Any],
        context: str = ""
    ) -> Dict[str, Any]:
        """
        Analyze data and generate insights.
        
        Args:
            question: Original question
            data: Retrieved data (from database or documents)
            context: Optional additional context
            
        Returns:
            Dictionary with analysis results
        """
        question = clean_text(question)
        logger.info(f"Analyzing data for: {question[:50]}...")
        
        data_str = json.dumps(data, default=str)
        prompt = get_analysis_prompt(question, data_str, context)
        
        try:
            response = self.model.generate(prompt, max_tokens=300)
            result = extract_json(response)
            
            if result and 'analysis' in result:
                logger.info("Analysis completed")
                return result
            
            # Fallback to simple analysis
            return {
                "analysis": response,
                "key_findings": [],
                "patterns": [],
                "insights": []
            }
        
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            return {
                "analysis": f"Error analyzing data: {e}",
                "key_findings": [],
                "patterns": [],
                "insights": []
            }
    
    def categorize_performance(self, cgpa: float) -> str:
        """
        Categorize student performance based on CGPA.
        
        Args:
            cgpa: CGPA score
            
        Returns:
            Performance category
        """
        if cgpa >= 3.8:
            return "Excellent"
        elif cgpa >= 3.5:
            return "Very Good"
        elif cgpa >= 3.0:
            return "Good"
        elif cgpa >= 2.5:
            return "Average"
        else:
            return "Below Average"
    
    def compare_students(self, students: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare students' performance.
        
        Args:
            students: List of student records
            
        Returns:
            Comparison analysis
        """
        if not students:
            return {"comparison": "No students to compare"}
        
        cgpas = [s.get('cgpa', 0) for s in students]
        
        analysis = {
            "total_students": len(students),
            "avg_cgpa": sum(cgpas) / len(cgpas),
            "max_cgpa": max(cgpas),
            "min_cgpa": min(cgpas),
            "top_student": max(students, key=lambda x: x.get('cgpa', 0)).get('name'),
            "bottom_student": min(students, key=lambda x: x.get('cgpa', 0)).get('name'),
        }
        
        return analysis


def get_analysis_agent() -> AnalysisAgent:
    """Get analysis agent instance."""
    return AnalysisAgent()
