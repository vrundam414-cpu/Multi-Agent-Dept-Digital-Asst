#!/usr/bin/env python
"""
LLM Student Assistant - Entry Point Reference

This file provides guidance on how to use the system.
"""

print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║         LLM STUDENT ASSISTANT - MULTI-AGENT SYSTEM              ║
║                                                                  ║
║  A sophisticated system that answers student data queries      ║
║  and knowledge questions using a multi-agent architecture      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

📚 QUICK REFERENCE GUIDE
========================

1️⃣  FIRST TIME SETUP
====================

Step 1: Install dependencies
   $ pip install -r requirements.txt

Step 2: Download/verify models
   $ python -c "from transformers import AutoModel; AutoModel.from_pretrained('mistral-7b-instruct-v0.1')"

Step 3: Initialize system
   $ python initialize.py

Step 4: Test setup
   $ python test_setup.py

Step 5: Choose your interface (see below)


2️⃣  RUNNING THE SYSTEM
======================

Option A: Chat Interface (Recommended for users)
   $ streamlit run app/chat_interface/streamlit_app.py
   → Opens interactive chat at http://localhost:8501

Option B: REST API (For developers/integration)
   $ python -m uvicorn app.api_server.main_api:app --reload
   → API available at http://127.0.0.1:8000
   
Option C: Python Script (For automation)
   $ python examples.py
   → Runs usage examples and demonstrations

Option D: Direct Usage (For programmatic access)
   from orchestrator.agent_pipeline import get_pipeline
   pipeline = get_pipeline()
   result = pipeline.process_question("Your question here")
   print(result['final_response'])


3️⃣  EXAMPLE QUERIES
===================

STUDENT DATA Questions:
   • "What is Alice's CGPA?"
   • "Who are the top 5 students?"
   • "What's the average CGPA?"
   • "How many students have CGPA above 3.8?"
   • "Compare Alice and Bob's performance"

KNOWLEDGE Questions:
   • "What is machine learning?"
   • "Explain neural networks"
   • "How does deep learning work?"
   • "What are transformers in NLP?"
   • "Explain natural language processing"


4️⃣  DOCUMENTATION
=================

Main Documentation:
   📖 README.md          → Complete project guide
   ⚡ QUICKSTART.md      → 5-minute getting started
   🏗️  ARCHITECTURE.md   → System design details
   🐛 TROUBLESHOOTING.md → Problem solving guide
   📋 PROJECT_SUMMARY.md → Completion checklist

Code Files:
   agents/               → 10 specialized agents
   rag/                  → RAG pipeline components
   models/               → LLM model interface
   database/             → Student database
   config/               → Configuration settings
   utils/                → Utility functions
   app/                  → Chat UI & API


5️⃣  CONFIGURATION
=================

Edit config/settings.py to customize:
   • Model parameters (temperature, tokens, etc.)
   • Embedding settings
   • Database paths
   • API host/port
   • Logging level
   • Cache settings


6️⃣  ADDING DATA
================

Add Student Data:
   • Edit data/students.csv with more students
   • Run initialize.py to reload

Add Knowledge Documents:
   • Place PDF files in data/pdf_documents/
   • Run initialize.py to process PDFs

Add PDFs without reinitializing:
   Place PDFs in data/pdf_documents/
   They'll be loaded on next system start


7️⃣  API USAGE
=============

Single Question:
   curl -X POST "http://127.0.0.1:8000/api/question" \\
     -H "Content-Type: application/json" \\
     -d '{"question": "What is Alice's CGPA?"}'

Batch Questions:
   curl -X POST "http://127.0.0.1:8000/api/batch-questions" \\
     -H "Content-Type: application/json" \\
     -d '[
       "Who are the top students?",
       "What is machine learning?"
     ]'

Health Check:
   curl http://127.0.0.1:8000/health

System Info:
   curl http://127.0.0.1:8000/api/info


8️⃣  TROUBLESHOOTING
===================

Issue: Model won't load
   → Check: pip list | grep transformers
   → Fix: pip install transformers torch

Issue: FAISS not found
   → Fix: pip install faiss-cpu

Issue: Database errors
   → Fix: python -c "from database.students_db.database import get_database; db = get_database()"

Issue: No PDFs loaded
   → Check: ls data/pdf_documents/
   → Fix: Place PDFs in correct folder, run initialize.py

See TROUBLESHOOTING.md for detailed solutions


9️⃣  DEVELOPMENT
================

Adding New Agent:
   1. Create agents/new_agent/new_agent.py
   2. Add to orchestrator/agent_pipeline.py
   3. Create prompts in prompts/prompt_templates.py

Running Tests:
   $ python test_setup.py         # Validate setup
   $ python examples.py             # Try examples

Enable Debug Logging:
   In config/settings.py: LOG_LEVEL = "DEBUG"
   Check logs/app.log for detailed logs


🔟  PROJECT STRUCTURE
====================

llm_student_assistant/
├── agents/                 # 10 specialized agents
├── app/
│   ├── chat_interface/     # Streamlit UI
│   └── api_server/         # FastAPI backend
├── rag/                    # RAG pipeline
│   ├── pdf_loader/
│   ├── text_chunker/
│   ├── embeddings/
│   └── vector_store/
├── models/                 # LLM interface
├── database/               # Student database
├── config/                 # Settings
├── utils/                  # Utilities
├── prompts/                # Prompt templates
├── data/
│   ├── students.csv        # Sample data
│   └── pdf_documents/      # Knowledge PDFs
├── orchestrator/           # Pipeline manager
├── initialize.py           # Setup script
├── test_setup.py           # Validation tests
├── examples.py             # Usage examples
├── requirements.txt        # Dependencies
└── README.md               # Main documentation


11️⃣ KEY FACTS
==============

System Architecture:
   ✓ 10 specialized agents
   ✓ Modular design
   ✓ Dual knowledge sources (database + RAG)
   ✓ Intelligent routing
   ✓ Error handling & caching

Features:
   ✓ Streamlit chat interface
   ✓ REST API backend
   ✓ FAISS vector search
   ✓ SQL query generation
   ✓ PDF document processing
   ✓ Embedding generation
   ✓ Comprehensive logging

Technologies:
   ✓ Python 3.10+
   ✓ Mistral 7B LLM
   ✓ PyTorch
   ✓ HuggingFace Transformers
   ✓ FAISS
   ✓ Streamlit + FastAPI

Status: ✅ Production Ready


1️⃣2️⃣ GETTING HELP
================

1. Check QUICKSTART.md for quick solutions
2. Check TROUBLESHOOTING.md for known issues
3. Check ARCHITECTURE.md for system design
4. Review README.md for full documentation
5. Run test_setup.py to diagnose problems
6. Check logs/app.log for error details
7. Run examples.py to understand usage


1️⃣3️⃣ NEXT STEPS
===============

After setup:
   1. Run test_setup.py to validate
   2. Try some example queries
   3. Check out the code structure
   4. Read ARCHITECTURE.md for design details
   5. Experiment with configuration
   6. Extend with custom agents

For Production:
   1. Complete TROUBLESHOOTING.md checklist
   2. Configure logging appropriately
   3. Set up monitoring
   4. Prepare deployment environment
   5. Test API thoroughly
   6. Secure endpoints if needed


════════════════════════════════════════════════════════════════════

📞 QUICK COMMANDS CHEAT SHEET
════════════════════════════════════════════════════════════════════

Setup:
   pip install -r requirements.txt
   python initialize.py
   python test_setup.py

Run:
   streamlit run app/chat_interface/streamlit_app.py    # Chat UI
   python -m uvicorn app.api_server.main_api:app --reload  # API
   python examples.py                                       # Examples

Debug:
   python -c "from config.settings import *; print('OK')"
   tail -f logs/app.log
   python -c "from database.students_db.database import get_database; print(get_database().get_all_students())"

API:
   curl http://127.0.0.1:8000/health
   curl -X POST http://127.0.0.1:8000/api/question -H "Content-Type: application/json" -d '{"question":"Question here"}'

════════════════════════════════════════════════════════════════════

Happy coding! 🚀

For the latest information, check the documentation files:
   • README.md - Comprehensive guide
   • QUICKSTART.md - Getting started
   • ARCHITECTURE.md - System design
   • TROUBLESHOOTING.md - Problem solving
""")

if __name__ == "__main__":
    print("This is a reference guide. See above for usage information.")
