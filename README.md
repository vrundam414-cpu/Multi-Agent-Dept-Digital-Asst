# LLM Student Assistant

A sophisticated multi-agent LLM system that intelligently routes questions to appropriate knowledge sources - either a student database or RAG-powered document retrieval.

## 🎯 Overview

The system answers two types of questions:
1. **Student Data Queries**: CGPA, marks, comparisons, and statistics
2. **Knowledge Questions**: Theoretical concepts from PDF documents

## 🏗️ Architecture

### Multi-Agent Pipeline

The system uses 10 specialized agents that work together:

```
User Question
    ↓
[Intent Agent] - Detect intent (student_data, knowledge, etc.)
    ↓
[Entity Agent] - Extract entities (names, metrics, etc.)
    ↓
[Router Agent] - Route to database or documents
    ↓
    ├─→ DATABASE PATH                    DOCUMENTS PATH ←─┤
    │                                                      │
    [SQL Agent]                      [RAG Query Agent]
         ↓                                ↓
    [Retrieval Agent]            [Vector Search Agent]
         ↓                                ↓
         └──────────→ [Context Agent] ←──┘
                           ↓
                    [Analysis Agent]
                           ↓
                   [Explanation Agent]
                           ↓
                    Final Response
```

### Components

- **Agents** (`agents/`): Ten specialized agents for different tasks
- **RAG Pipeline** (`rag/`): PDF loading, chunking, embeddings, vector search
- **Models** (`models/`): Mistral 7B LLM interface
- **Database** (`database/`): SQLite student database
- **Orchestrator** (`orchestrator/`): Pipeline management
- **Interfaces** (`app/`): Streamlit chat and FastAPI server

## 📋 Requirements

```
Python 3.10+
CUDA (optional, for GPU acceleration)
```

## 🚀 Installation

### 1. Clone and Setup

```bash
cd llm_student_assistant
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize System

The initialization script loads student data and processes PDFs:

```bash
python initialize.py
```

This will:
- Load student data from `data/students.csv`
- Load PDFs from `data/pdf_documents/`
- Create document chunks
- Generate embeddings
- Build FAISS vector index
- Save indices to `rag/vector_store/`

## 📁 Project Structure

```
llm_student_assistant/
├── app/
│   ├── chat_interface/
│   │   └── streamlit_app.py          # Streamlit UI
│   └── api_server/
│       └── main_api.py                # FastAPI backend
│
├── agents/
│   ├── intent_agent/                  # Intent detection
│   ├── entity_agent/                  # Entity extraction
│   ├── router_agent/                  # Query routing
│   ├── sql_agent/                     # SQL generation
│   ├── retrieval_agent/               # Database queries
│   ├── rag_query_agent/               # Query rewriting
│   ├── vector_search_agent/           # Semantic search
│   ├── context_agent/                 # Context building
│   ├── analysis_agent/                # Data analysis
│   └── explanation_agent/             # Response generation
│
├── orchest/
│   └── agent_pipeline.py              # Pipeline orchestrator
│
├── rag/
│   ├── pdf_loader/                    # PDF document loading
│   ├── text_chunker/                  # Document chunking
│   ├── embeddings/                    # Embedding generation
│   └── vector_store/                  # FAISS vector database
│
├── models/
│   └── mistral_loader.py              # Mistral LLM interface
│
├── database/
│   └── students_db/
│       └── database.py                # SQLite interface
│
├── config/
│   └── settings.py                    # Configuration
│
├── utils/
│   ├── logger.py                      # Logging setup
│   ├── helpers.py                     # Utility functions
│   └── cache.py                       # Caching utility
│
├── prompts/
│   └── prompt_templates.py            # Agent prompts
│
├── data/
│   ├── students.csv                   # Sample student data
│   └── pdf_documents/                 # PDF storage folder
│
├── initialize.py                      # Initialization script
├── requirements.txt                   # Dependencies
└── README.md                          # This file
```

## 🎮 Usage

### Option 1: Streamlit Chat Interface

```bash
streamlit run app/chat_interface/streamlit_app.py
```

Opens interactive chat at `http://localhost:8501`

Features:
- Real-time chat interface
- Pipeline visualization
- Debug mode for detailed logs
- Chat history

### Option 2: FastAPI Server

```bash
python -m uvicorn app.api_server.main_api:app --reload
```

Server runs at `http://127.0.0.1:8000`

API Endpoints:
- `GET /health` - Health check
- `POST /api/question` - Process single question
- `POST /api/batch-questions` - Process multiple questions
- `GET /api/info` - System information

Example:
```bash
curl -X POST "http://127.0.0.1:8000/api/question" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the average CGPA?"}'
```

## 💬 Example Queries

### Student Data Questions

- "What is Alice's CGPA?"
- "Who are the top 5 students?"
- "What's the average CGPA of the class?"
- "Compare Alice and Bob's performance"
- "How many students have a CGPA above 3.8?"

### Knowledge Questions

- "What is machine learning?"
- "Explain the concept of neural networks"
- "How does deep learning work?"
- "What are transformers in NLP?"

## ⚙️ Configuration

Edit `config/settings.py` to modify:

```python
# Model settings
MODEL_ID = "mistral-7b-instruct-v0.1"
MAX_TOKENS = 512
TEMPERATURE = 0.7

# Embeddings
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# RAG
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_CHUNKS = 5

# API
API_HOST = "127.0.0.1"
API_PORT = 8000
```

## 📊 Data Format

### Student Database

SQLite table `students`:
```
student_id (INTEGER PRIMARY KEY)
name (TEXT)
cgpa (REAL)
created_at (TIMESTAMP)
updated_at (TIMESTAMP)
```

### CSV Format

`data/students.csv`:
```
student_id,name,cgpa
1,Alice Johnson,3.95
2,Bob Smith,3.65
...
```

### PDF Documents

Place PDF files in `data/pdf_documents/`:
```
data/pdf_documents/
├── machine_learning.pdf
├── deep_learning.pdf
├── neural_networks.pdf
└── ...
```

## 🔍 How It Works

### Database Route (Student Data)

1. **Intent Detection** → Determines intent is "student_data"
2. **Entity Extraction** → Finds student names, metrics
3. **Router** → Routes to "database"
4. **SQL Generation** → Converts question to SQL
5. **Retrieval** → Executes query
6. **Analysis** → Analyzes results (comparisons, statistics)
7. **Explanation** → Generates conversational response

### Document Route (Knowledge)

1. **Intent Detection** → Determines intent is "knowledge"
2. **Entity Extraction** → Extracts topic entities
3. **Router** → Routes to "documents"
4. **Query Rewriting** → Generates semantic variants
5. **Vector Search** → Finds similar chunks (FAISS)
6. **Context Building** → Combines relevant chunks
7. **Analysis** → Analyzes context
8. **Explanation** → Generates comprehensive response

## 🚀 Performance Optimization

### Caching
The system includes built-in caching to avoid redundant processing:
```python
from utils.cache import get_cached, set_cached

# Retrieve cached result
result = get_cached("query_key")

# Cache new result
set_cached("query_key", result)
```

### Vector Search
- Uses FAISS for O(1) approximate nearest neighbor search
- Stores embeddings from sentence-transformers
- Configurable TOP_K for retrieval results

### Model Loading
- Models are loaded once and cached globally
- Supports 8-bit quantization for smaller memory footprint
- GPU acceleration available with CUDA

## 🧪 Testing

### Test Single Question (Python)

```python
from orchestrator.agent_pipeline import get_pipeline

pipeline = get_pipeline()
result = pipeline.process_question("What is Alice's CGPA?")
print(result['final_response'])
```

### Test Database

```python
from database.students_db.database import get_database

db = get_database()
students = db.get_all_students()
print(f"Total: {len(students)}")
```

### Test RAG

```python
from rag.vector_store.faiss_store import get_vector_store
from rag.embeddings.generator import get_embedding_generator

embeddings_gen = get_embedding_generator()
vector_store = get_vector_store()

query_embedding = embeddings_gen.encode("machine learning")
results = vector_store.search(query_embedding[0])
print(f"Found {len(results)} results")
```

## 🔧 Troubleshooting

### Model Loading Issues

```bash
# Download model manually
python -c "from transformers import AutoModel; AutoModel.from_pretrained('mistral-7b-instruct-v0.1')"
```

### FAISS Not Found

```bash
# For CPU (default)
pip install faiss-cpu

# For GPU (with CUDA)
pip install faiss-gpu
```

### No PDFs Loaded

1. Check `data/pdf_documents/` exists
2. Ensure PDFs are actual PDF files
3. Run initialization again: `python initialize.py`

### Database Not Initializing

```bash
# Check database path
python -c "from config.settings import DATABASE_PATH; print(DATABASE_PATH)"

# Manually load CSV
python -c "from database.students_db.database import get_database; db = get_database(); db.load_from_csv()"
```

## 📈 Extending the System

### Add New Agent

1. Create module in `agents/new_agent/`
2. Inherit from base patterns in existing agents
3. Add to pipeline in `orchestrator/agent_pipeline.py`

### Add New Data Source

1. Implement database interface in `database/`
2. Add query handler in relevant agent
3. Update router logic

### Add Vector Search Features

1. Extend `rag/vector_store/faiss_store.py`
2. Add metadata filtering or different similarity metrics
3. Update embedding strategy

## 📚 API Documentation

### POST /api/question

Process a single question.

**Request:**
```json
{
  "question": "What is Alice's CGPA?",
  "show_pipeline": true
}
```

**Response:**
```json
{
  "question": "What is Alice's CGPA?",
  "final_response": "Alice Johnson has a CGPA of 3.95, which is excellent.",
  "execution_time": 2.34,
  "steps": [
    {"step": "intent_detection", "result": {...}},
    {"step": "entity_extraction", "result": {...}},
    ...
  ],
  "error": null
}
```

## 🐛 Debugging

Enable debug mode in Streamlit to see:
- Full pipeline steps
- Agent outputs
- Timing information
- Error logs

Or check logs:
```bash
tail -f logs/app.log
```

## 📝 License

This project is provided as-is for educational purposes.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional agents for specialized tasks
- Integration with more data sources
- Advanced caching strategies
- Performance optimizations
- Additional LLM models

## 📞 Support - 8197736731

For issues or questions:
1. Check troubleshooting section
2. Review logs in `logs/app.log`
3. Enable debug mode for detailed information

---

Built with ❤️ using Mistral 7B, FAISS, and FastAPI
