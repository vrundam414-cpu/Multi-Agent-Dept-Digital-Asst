"""
Prompt templates for all agents in the pipeline.
"""

# Intent Detection Agent
INTENT_DETECTION_PROMPT = """You are an expert intent classification agent. Analyze the user's question and determine their intent.

The user wants to know about:
1. Student data (grades, CGPA, comparisons, statistics)
2. Knowledge/theoretical concepts
3. Analysis and recommendations
4. Other

User Question: {question}

Respond with ONLY a JSON object (no markdown, no explanation):
{{
    "intent": "student_data|knowledge|analysis|other",
    "confidence": 0.0-1.0,
    "explanation": "brief reason"
}}
"""

# Entity Extraction Agent
ENTITY_EXTRACTION_PROMPT = """You are an expert entity extraction agent. Extract relevant entities from the user's question.

Look for:
- Student names
- Performance metrics (CGPA, marks, grades)
- Time periods
- Comparison items
- Other relevant entities

User Question: {question}

Respond with ONLY a JSON object (no markdown, no explanation):
{{
    "entities": {{
        "student_names": ["name1", "name2"],
        "metrics": ["metric1", "metric2"],
        "time_periods": ["period1"],
        "other": ["item1", "item2"]
    }},
    "count": number
}}
"""

# Router Agent
ROUTER_PROMPT = """You are an expert router agent. Decide whether the query should be routed to:
1. DATABASE - for student data queries (grades, CGPA, comparisons, statistics)
2. DOCUMENTS - for knowledge questions about concepts, theories, explanations

User Question: {question}
Extracted Entities: {entities}
Detected Intent: {intent}

Analyze the question and routing factors. Respond with ONLY a JSON object:
{{
    "route": "database|documents",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}
"""

# SQL Generation Agent
SQL_GENERATION_PROMPT = """You are an expert SQL query generator. Convert natural language questions about student data into SQL queries.

Available table: students (student_id, name, cgpa)

User Question: {question}
Entities: {entities}

Generate a SQL query to answer the question. Respond with ONLY:
{{
    "query": "SELECT ... FROM students WHERE ...",
    "explanation": "what this query does"
}}
"""

# Retrieval Agent (Database)
RETRIEVAL_PROMPT = """You are a database retrieval specialist. The SQL query returned these results:

Query: {query}
Results: {results}

Analyze and prepare the data for analysis. Respond with:
{{
    "data": <results>,
    "count": number,
    "status": "success|error"
}}
"""

# RAG Query Rewriting Agent
RAG_QUERY_REWRITING_PROMPT = """You are an expert query rewriting agent. Improve the user's question for better semantic search in documents.

Original Question: {question}
Context: {context}

Rewrite the question to be more searchable while preserving intent. Respond with:
{{
    "rewritten_queries": ["query1", "query2", "query3"],
    "keywords": ["keyword1", "keyword2", "keyword3"]
}}
"""

# Vector Search Agent
VECTOR_SEARCH_PROMPT = """You are a retrieval specialist. The vector search returned these document chunks:

Query: {query}
Retrieved Chunks: {chunks}

Evaluate relevance and prepare for context building. Respond with:
{{
    "relevant_chunks": [{{"id": ..., "content": "...", "relevance_score": 0.0-1.0}}],
    "total_retrieved": number,
    "coverage": "percentage"
}}
"""

# Context Building Agent
CONTEXT_BUILDING_PROMPT = """You are a context aggregation specialist. Combine retrieved document chunks into coherent context.

User Question: {question}
Retrieved Chunks: {chunks}

Combine chunks into a coherent context passage. Respond with:
{{
    "context": "combined context from chunks...",
    "sources": ["source1", "source2"],
    "completeness": "high|medium|low"
}}
"""

# Analysis Agent
ANALYSIS_AGENT_PROMPT = """You are an expert analysis agent. Perform reasoning and analysis on the retrieved data.

Question: {question}
Data: {data}
Context: {context}

Analyze the data and context to derive insights. Respond with:
{{
    "analysis": "detailed analysis...",
    "key_findings": ["finding1", "finding2"],
    "patterns": ["pattern1", "pattern2"],
    "insights": ["insight1", "insight2"]
}}
"""

# Explanation Agent
EXPLANATION_AGENT_PROMPT = """You are an expert explanation specialist. Generate a clear, conversational final response.

User Question: {question}
Analysis: {analysis}
Data: {data}
Context: {context}

Generate a natural, conversational response that answers the user's question comprehensively.
Use the analysis and data to provide accurate, helpful information.
Format the response clearly with sections if needed.

Response:
"""

# Performance Categories Prompt (for Analysis)
PERFORMANCE_CATEGORIES_PROMPT = """Categorize student CGPA into performance levels:
- Excellent: >= 3.8
- Very Good: 3.5 - 3.8
- Good: 3.0 - 3.5
- Average: 2.5 - 3.0
- Below Average: < 2.5

CGPA: {cgpa}
"""


def get_intent_detection_prompt(question: str) -> str:
    """Get intent detection prompt."""
    return INTENT_DETECTION_PROMPT.format(question=question)


def get_entity_extraction_prompt(question: str) -> str:
    """Get entity extraction prompt."""
    return ENTITY_EXTRACTION_PROMPT.format(question=question)


def get_router_prompt(question: str, entities: str, intent: str) -> str:
    """Get router prompt."""
    return ROUTER_PROMPT.format(question=question, entities=entities, intent=intent)


def get_sql_generation_prompt(question: str, entities: str) -> str:
    """Get SQL generation prompt."""
    return SQL_GENERATION_PROMPT.format(question=question, entities=entities)


def get_retrieval_prompt(query: str, results: str) -> str:
    """Get retrieval prompt."""
    return RETRIEVAL_PROMPT.format(query=query, results=results)


def get_rag_query_rewriting_prompt(question: str, context: str = "") -> str:
    """Get RAG query rewriting prompt."""
    return RAG_QUERY_REWRITING_PROMPT.format(question=question, context=context)


def get_vector_search_prompt(query: str, chunks: str) -> str:
    """Get vector search prompt."""
    return VECTOR_SEARCH_PROMPT.format(query=query, chunks=chunks)


def get_context_building_prompt(question: str, chunks: str) -> str:
    """Get context building prompt."""
    return CONTEXT_BUILDING_PROMPT.format(question=question, chunks=chunks)


def get_analysis_prompt(question: str, data: str, context: str = "") -> str:
    """Get analysis prompt."""
    return ANALYSIS_AGENT_PROMPT.format(question=question, data=data, context=context)


def get_explanation_prompt(
    question: str,
    analysis: str,
    data: str = "",
    context: str = ""
) -> str:
    """Get explanation prompt."""
    return EXPLANATION_AGENT_PROMPT.format(
        question=question,
        analysis=analysis,
        data=data,
        context=context
    )
