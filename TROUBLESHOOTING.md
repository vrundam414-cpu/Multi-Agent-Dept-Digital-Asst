# Troubleshooting Guide

## Common Issues and Solutions

### 1. Model Loading Issues

**Problem: "Failed to load model" error**

```
Error: Failed to load model: mistral-7b-instruct-v0.1
```

**Solutions:**
```bash
# Check if model exists locally
python -c "from transformers import AutoModel; AutoModel.from_pretrained('mistral-7b-instruct-v0.1')"

# Pre-download the model
python -c "
from transformers import AutoTokenizer, AutoModelForCausalLM
tokenizer = AutoTokenizer.from_pretrained('mistral-7b-instruct-v0.1')
model = AutoModelForCausalLM.from_pretrained('mistral-7b-instruct-v0.1')
print('Model downloaded successfully')
"

# Check disk space
df -h  # On Linux/Mac
dir C:\  # On Windows
```

**Root Causes:**
- Insufficient disk space (models are ~7-15GB)
- No internet connection during download
- Incorrect model ID in config

---

### 2. FAISS Vector Store Issues

**Problem: "FAISS not available" or "faiss-cpu not found"**

**Solutions:**
```bash
# Install FAISS CPU version
pip install faiss-cpu

# For GPU support (requires CUDA)
pip install faiss-gpu

# Verify installation
python -c "import faiss; print(faiss.__version__)"
```

**Problem: Vector store not initialized**

**Solutions:**
```bash
# Force reinitialize
python -c "
from rag.vector_store.faiss_store import get_vector_store
store = get_vector_store()
store.clear()
print('Vector store cleared')
"

# Check vector store stats
python -c "
from rag.vector_store.faiss_store import get_vector_store
store = get_vector_store()
print(store.get_stats())
"
```

---

### 3. Database Issues

**Problem: "No such table: students" error**

**Solutions:**
```bash
# Reinitialize database
python -c "
from database.students_db.database import get_database
db = get_database()
print('Database initialized')
"

# Load CSV data
python -c "
from database.students_db.database import get_database
from config.settings import STUDENTS_CSV_PATH
db = get_database()
db.load_from_csv(str(STUDENTS_CSV_PATH))
print('Data loaded from CSV')
"

# Check database path and contents
python -c "
from config.settings import DATABASE_PATH
from database.students_db.database import get_database
print(f'Database path: {DATABASE_PATH}')
db = get_database()
students = db.get_all_students()
print(f'Total students: {len(students)}')
"
```

**Problem: "database is locked" error**

**Solutions:**
```bash
# Close all connections
python -c "
from database.students_db.database import close_database
close_database()
print('Database connections closed')
"

# Delete and recreate database
rm database/students.db  # On Linux/Mac
del database\students.db  # On Windows

python initialize.py  # Reinitialize
```

---

### 4. PDF Loading Issues

**Problem: "No PDFs found in directory"**

**Solutions:**
```bash
# Check PDF directory exists and has files
ls data/pdf_documents/  # On Linux/Mac
dir data\pdf_documents  # On Windows

# Verify PDF files
python -c "
from pathlib import Path
pdf_dir = Path('data/pdf_documents')
pdfs = list(pdf_dir.glob('*.pdf'))
print(f'Found {len(pdfs)} PDFs')
for pdf in pdfs:
    print(f'  - {pdf.name}')
"

# Manually load PDF
python -c "
from rag.pdf_loader.loader import PDFLoader
loader = PDFLoader()
docs = loader.load_all_pdfs()
print(f'Loaded {len(docs)} documents')
"
```

**Problem: PDF text extraction fails**

**Solutions:**
```bash
# Check PyPDF2 installation
pip install PyPDF2

# Test PDF reading
python -c "
from PyPDF2 import PdfReader
pdf_path = 'data/pdf_documents/your_file.pdf'
try:
    reader = PdfReader(pdf_path)
    print(f'PDF has {len(reader.pages)} pages')
except Exception as e:
    print(f'Error: {e}')
"
```

---

### 5. Streamlit Interface Issues

**Problem: "Streamlit not found" or import error**

**Solutions:**
```bash
pip install streamlit

# Verify installation
streamlit --version
```

**Problem: "Port 8501 already in use"**

**Solutions:**
```bash
# Find process using port 8501
netstat -tulpn | grep 8501  # On Linux
lsof -i :8501  # On Mac
netstat -ano | findstr :8501  # On Windows

# Kill the process or use different port
streamlit run app/chat_interface/streamlit_app.py --server.port 8502
```

**Problem: Models loading very slowly in Streamlit**

**Solutions:**
```python
# Add caching in streamlit_app.py
@st.cache_resource
def get_pipeline():
    return get_pipeline()

# Or preload model
python -c "from models.mistral_loader import get_model; m = get_model()"
```

---

### 6. API Server Issues

**Problem: "Port 8000 already in use"**

**Solutions:**
```bash
# Use different port
python -m uvicorn app.api_server.main_api:app --port 8001

# Or kill process on port 8000
# Linux/Mac: lsof -i :8000 | awk 'NR!=1 {print $2}' | xargs kill -9
# Windows: netstat -ano | findstr :8000
```

**Problem: "Could not find module "app.api_server.main_api""**

**Solutions:**
```bash
# Ensure you're in the project root
cd llm_student_assistant

# Use correct path for imports
python -m uvicorn app.api_server.main_api:app --reload
```

---

### 7. Memory Issues

**Problem: "CUDA out of memory" or "killed" process**

**Solutions:**
```python
# Use CPU instead
python -c "
from config.settings import settings
# Edit config to use CPU
"

# Or use model quantization
from models.mistral_loader import MistralModelLoader
model = MistralModelLoader(use_8bit=True)

# Check available memory
python -c "
import torch
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'Current GPU memory: {torch.cuda.memory_allocated()} bytes')
"
```

---

### 8. Configuration Issues

**Problem: "Settings attribute not found"**

**Solutions:**
```bash
# Verify config/settings.py exists
python -c "
from config.settings import *
print('Configuration loaded successfully')
"

# Check specific setting
python -c "
from config.settings import MODEL_ID, CHUNK_SIZE
print(f'Model: {MODEL_ID}')
print(f'Chunk size: {CHUNK_SIZE}')
"
```

---

### 9. Import Errors

**Problem: "ModuleNotFoundError: No module named 'X'"**

**Solutions:**
```bash
# Install missing dependencies
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"

# Verify you're in the right directory
echo $PWD  # On Linux/Mac
cd  # On Windows

# Reinstall all packages
pip uninstall -y -r requirements.txt && pip install -r requirements.txt
```

---

### 10. Logging and Debugging

**Enable debug logging:**

```python
# In any script
from config.settings import LOG_LEVEL, LOG_FILE
from utils.logger import logger

logger.info("Debug message")
logger.error("Error message")

# Check log file
tail -f logs/app.log  # On Linux/Mac
Get-Content -Tail 100 logs/app.log  # On Windows
```

**Increase log verbosity:**

Edit `config/settings.py`:
```python
LOG_LEVEL = "DEBUG"  # Changed from "INFO"
```

---

## Performance Optimization

### Slow LLM Generation

```bash
# Use GPU
# Install CUDA and PyTorch GPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Reduce context size
# Edit config/settings.py
MAX_TOKENS = 256  # Reduced from 512

# Use quantized model
from models.mistral_loader import MistralModelLoader
model = MistralModelLoader(use_8bit=True)
```

### Slow Vector Search

```python
# Already using FAISS which is optimized
# Reduce TOP_K_CHUNKS to retrieve fewer results
# Edit config/settings.py
TOP_K_CHUNKS = 3  # Reduced from 5

# Or use smaller batch sizes in inference
```

### High Memory Usage

```bash
# Clear caches
python -c "
from utils.cache import clear_cache
clear_cache()
print('Cache cleared')
"

# Monitor memory
python -c "
import psutil
process = psutil.Process()
print(f'Memory usage: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"
```

---

## Testing Checklist

Before reporting issues, verify:

```bash
# 1. Dependencies installed
pip list | grep -E "transformers|faiss|streamlit|fastapi"

# 2. Database working
python test_setup.py

# 3. Configuration correct
python -c "from config.settings import *; print('OK')"

# 4. Models downloading
python -c "from models.mistral_loader import get_model; m = get_model()"

# 5. RAG system initialized
python initialize.py

# 6. Logs accessible
tail -f logs/app.log
```

---

## Getting Help

1. Check log file: `logs/app.log`
2. Run test suite: `python test_setup.py`
3. Try examples: `python examples.py`
4. Review architecture: See `ARCHITECTURE.md`
5. Check configuration: `config/settings.py`

---

## Common Error Messages Reference

| Error | Likely Cause | Solution |
|-------|-------------|----------|
| "Failed to load model" | Model not downloaded | Download manually or check disk space |
| "No module named 'transformers'" | Missing dependency | `pip install -r requirements.txt` |
| "CUDA out of memory" | Insufficient GPU RAM | Use CPU or 8-bit quantization |
| "ModuleNotFoundError" | Wrong directory or missing package | Verify dir and reinstall packages |
| "Port already in use" | Another process using port | Change port or kill process |
| "File not found" | Wrong path or missing file | Verify file exists and path is correct |
| "Database locked" | Concurrent access | Close connections and retry |
| "Vector store empty" | PDFs not loaded | Run `initialize.py` |

---

Still stuck? Enable debug logging and share with the development team.
