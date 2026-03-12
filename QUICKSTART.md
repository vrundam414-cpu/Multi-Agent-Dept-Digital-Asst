# LLM Student Assistant - Quick Start Guide

## 🚀 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize System
```bash
python initialize.py
```
This loads student data and processes PDFs.

### 3. Run Tests
```bash
python test_setup.py
```
Verify everything is working correctly.

## 💬 Launch Chat Interface

```bash
streamlit run app/chat_interface/streamlit_app.py
```

Open browser → http://localhost:8501

## 🔗 Launch API Server

```bash
python -m uvicorn app.api_server.main_api:app --reload
```

API available at → http://127.0.0.1:8000

Try it:
```bash
curl -X POST "http://127.0.0.1:8000/api/question" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top students?"}'
```

## 📚 Example Queries

### Student Data
- "What is Alice Johnson's CGPA?"
- "Who are the top 5 students?"
- "What's the average CGPA?"
- "Compare Alice and Bob"

### Knowledge
- "What is machine learning?"
- "Explain neural networks"
- "How does deep learning work?"

## 🐛 Troubleshooting

**No model loaded?**
```bash
python -c "from transformers import AutoModel; AutoModel.from_pretrained('mistral-7b-instruct-v0.1')"
```

**Database issues?**
```bash
python -c "from database.students_db.database import get_database; db = get_database(); print(len(db.get_all_students()))"
```

**FAISS not found?**
```bash
pip install faiss-cpu
```

## 📖 Full Documentation

See [README.md](README.md) for complete documentation.

## 📁 Project Layout

```
llm_student_assistant/
├── app/                  # Streamlit & FastAPI
├── agents/               # 10 specialized agents
├── rag/                  # RAG pipeline (PDF, embeddings, vector search)
├── database/             # Student database
├── models/               # LLM interface
├── config/               # Configuration
├── initialize.py         # Setup script
├── test_setup.py         # Validation tests
├── examples.py           # Usage examples
└── README.md            # Full docs
```

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Run initialize.py
3. ✅ Run test_setup.py
4. ✅ Launch chat or API
5. ✅ Try example queries

## 📝 Notes

- Student data: `data/students.csv`
- PDF documents: `data/pdf_documents/`
- Configuration: `config/settings.py`
- Logs: `logs/app.log`

Happy querying! 🎉
