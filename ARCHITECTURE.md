# Architecture & Design Patterns

## System Architecture Overview

The LLM Student Assistant is built with a **modular multi-agent architecture** following these design principles:

- **Separation of Concerns**: Each agent has a single responsibility
- **Loose Coupling**: Agents communicate through standardized interfaces
- **High Cohesion**: Related functionality is grouped together
- **Scalability**: New agents can be added without modifying existing code

## Agent Communication Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    User Question                            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │    Agent Pipeline Orchestrator │
         │   (agent_pipeline.py)         │
         └───────────┬─────────────────┬─┘
                     │                 │
         ┌───────────▼──────┐  ┌──────▼──────────┐
         │  Intent Agent    │  │  Entity Agent   │
         │ (Detect intent)  │  │(Extract entities│
         └─────────┬────────┘  └────────┬────────┘
                   └────────────┬───────┘
                                │
                   ┌────────────▼────────────┐
                   │    Router Agent        │
                   │ (Route query)          │
                   └────────┬────────┬──────┘
                            │        │
                ┌───────────▼──┐  ┌─▼──────────────┐
                │ DATABASE     │  │ DOCUMENTS      │
                │ PATH         │  │ PATH           │
                │              │  │                │
        ┌───────▼──────┐   ┌──▼──▼─────────┐
        │ SQL Agent    │   │RAG Query Agent│
        └───────┬──────┘   └──┬────────────┘
                │             │
        ┌───────▼──────┐   ┌──▼──────────────────┐
        │Retrieval     │   │Vector Search Agent  │
        │Agent         │   │                     │
        └───────┬──────┘   └──┬──────────────────┘
                │             │
                │      ┌──────▼───────────┐
                │      │Context Agent     │
                │      │(Build context)   │
                │      └──────┬───────────┘
                │             │
                └─────────┬───┘
                          │
              ┌───────────▼──────────┐
              │ Analysis Agent       │
              │(Analyze data)        │
              └───────────┬──────────┘
                          │
              ┌───────────▼──────────┐
              │Explanation Agent     │
              │(Generate response)   │
              └───────────┬──────────┘
                          │
                  ┌───────▼────────┐
                  │ Final Response  │
                  └─────────────────┘
```

## Data Flow Paths

### Path 1: Database Route (Student Data Query)

```
Question: "Who are the top 5 students?"
    ↓
Intent: "student_data"
    ↓
Entities: {students: [], metrics: []}
    ↓
Router: "database"
    ↓
SQL: "SELECT * FROM students ORDER BY cgpa DESC LIMIT 5"
    ↓
Retrieved Data: [
    {id: 1, name: "Alice", cgpa: 3.95},
    {id: 15, name: "Olivia", cgpa: 3.89},
    ...
]
    ↓
Analysis: Compare students, identify patterns
    ↓
Response: "Alice Johnson leads with 3.95 CGPA..."
```

### Path 2: Document Route (Knowledge Query)

```
Question: "What is machine learning?"
    ↓
Intent: "knowledge"
    ↓
Entities: {topics: ["machine learning"]}
    ↓
Router: "documents"
    ↓
Rewritten Queries: [
    "machine learning definition",
    "what is ML",
    "machine learning overview"
]
    ↓
Retrieved Chunks: [
    {doc: "ml_basics.pdf", content: "ML is...", similarity: 0.92},
    {doc: "ml_basics.pdf", content: "Types of ML...", similarity: 0.88},
    {doc: "deep_learning.pdf", content: "DL is subset of ML...", similarity: 0.85}
]
    ↓
Combined Context: "Machine learning is... Types include..."
    ↓
Analysis: Analyze context for key concepts
    ↓
Response: "Machine learning is a subset of AI that enables..."
```

## RAG Pipeline Architecture

```
PDF Documents
    ↓
┌───────────────────┐
│  PDF Loader       │ → Extract text from PDFs
├───────────────────┤
│  Text Chunker     │ → Split into overlapping chunks
├───────────────────┤
│  Embeddings       │ → Convert chunks to vectors
│  (sentence-       │    using sentence-transformers
│   transformers)   │
├───────────────────┤
│  FAISS Vector DB  │ → Index vectors for fast search
│  (faiss_store.py) │
└───────────────────┘
    ↓
Vector Database on Disk
    ├── faiss_index (indexed vectors)
    └── metadata.pkl (chunk information)
```

## Module Dependencies

```
orchestrator/
    ├── imports: All 10 agents
    └── exports: Pipeline interface

agents/
├── intent_agent → models (LLM)
├── entity_agent → models (LLM)
├── router_agent → models (LLM)
├── sql_agent → models (LLM)
├── retrieval_agent → database
├── rag_query_agent → models (LLM)
├── vector_search_agent → rag/embeddings, rag/vector_store
├── context_agent → models (LLM)
├── analysis_agent → models (LLM)
└── explanation_agent → models (LLM)

rag/
├── pdf_loader → PyPDF2
├── text_chunker → (no external deps)
├── embeddings → sentence-transformers
└── vector_store → FAISS

models/
└── mistral_loader → transformers, torch

database/
└── students_db/database → sqlite3, pandas

utils/
├── logger → logging (stdlib)
├── helpers → json, re (stdlib)
└── cache → time, hashlib (stdlib)

config/
└── settings → pathlib (stdlib)
```

## Design Patterns Used

### 1. Singleton Pattern
Global instances created once and reused:
- Model loader (`get_model()`)
- Database (`get_database()`)
- Vector store (`get_vector_store()`)
- Pipeline (`get_pipeline()`)

### 2. Factory Pattern
Creation functions for agents:
- `get_intent_agent()`
- `get_entity_agent()`
- `get_sql_agent()`
- etc.

### 3. Pipeline/Orchestrator Pattern
Central pipeline coordinates all agents:
- Manages flow of control
- Passes data between agents
- Handles error scenarios

### 4. Caching Pattern
Results cached to avoid redundant processing:
- Query results cached
- Embedding results cached
- Configurable TTL

### 5. Template Method Pattern
Prompt templates structure agent behavior:
- Consistent prompt format across agents
- Easy to modify agent instructions
- Reusable prompt components

## Configuration Management

```python
config/settings.py
├── Path Settings
│   ├── BASE_DIR
│   ├── DATA_DIR, PDF_DIR
│   ├── DATABASE_DIR
│   ├── VECTOR_STORE_DIR
│
├── Model Settings
│   ├── MODEL_ID (Mistral model)
│   ├── MAX_TOKENS
│   ├── TEMPERATURE
│   ├── TOP_P
│
├── Embeddings Settings
│   ├── EMBEDDING_MODEL
│   ├── EMBEDDING_DIM
│
├── RAG Settings
│   ├── CHUNK_SIZE
│   ├── CHUNK_OVERLAP
│   ├── TOP_K_CHUNKS
│
├── API Settings
│   ├── API_HOST
│   ├── API_PORT
│
└── Other
    ├── CACHE_ENABLED
    ├── CACHE_TTL
    ├── LOG_LEVEL
```

## Error Handling Strategy

1. **Try-Catch in Each Agent**: Graceful degradation
2. **Fallback Mechanisms**: Default responses if LLM fails
3. **Logging**: All errors logged for debugging
4. **User Feedback**: Meaningful error messages to users

Example:
```python
try:
    result = llm.generate(prompt)
    return result
except Exception as e:
    logger.error(f"Error: {e}")
    return fallback_response()
```

## Performance Considerations

### Caching
- Query results cached with TTL
- Embedding vectors cached
- Reduces redundant LLM calls

### Vector Search
- FAISS provides O(1) lookup
- Approximate nearest neighbors (faster than exact)
- Configurable number of results

### Batch Processing
- API supports batch question processing
- Process multiple questions efficiently
- Reduces overhead

### Model Optimization
- 8-bit quantization option
- GPU acceleration support
- Optional model caching

## Extending the System

### Add New Agent

1. Create `agents/new_agent/new_agent.py`
2. Implement agent class with clear interface
3. Add to `orchestrator/agent_pipeline.py`
4. Create prompts in `prompts/prompt_templates.py`

### Add New Data Source

1. Create new module in appropriate directory
2. Implement interface matching existing patterns
3. Add routing logic in router agent
4. Update orchestrator to handle new route

### Add New LLM Model

1. Implement in `models/` directory
2. Follow `MistralModelLoader` interface
3. Update configuration in `config/settings.py`
4. Update model references in agents

## Testing Strategy

1. **Unit Tests**: Test individual agents
2. **Integration Tests**: Test agent interactions
3. **End-to-End Tests**: Full pipeline tests
4. **Performance Tests**: Execution time benchmarks

See `test_setup.py` and `examples.py` for testing utilities.

## Deployment Considerations

1. **Containerization**: Docker can optimize deployment
2. **Model Serving**: Deploy model separately for scalability
3. **API Rate Limiting**: Protect API from abuse
4. **Monitoring**: Track system health and performance
5. **Logging**: Comprehensive logging for debugging

## Security Considerations

1. **SQL Injection**: Parameters sanitized
2. **Input Validation**: User inputs validated
3. **Model Safety**: Model outputs reviewed
4. **Data Privacy**: No sensitive data logged
5. **Access Control**: API authentication (if needed)
