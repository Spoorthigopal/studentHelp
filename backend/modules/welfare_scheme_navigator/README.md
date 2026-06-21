# RAG Chatbot System - Complete Setup Guide

## 📋 Project Overview

This is a Retrieval-Augmented Generation (RAG) chatbot system for querying Indian welfare schemes and government programs.

**Architecture:**
- Backend: Python Flask API
- Vector Database: Pinecone
- Embeddings: OpenAI (text-embedding-3-small)
- LLM: OpenAI (gpt-3.5-turbo)
- Knowledge Base: JSON file with welfare schemes

---

## 🔍 What Was Fixed

### Issues Found
1. **No retrieval pipeline** - Only ingestion code existed
2. **No Flask API** - No endpoint for frontend to call
3. **Missing JSON file** - Knowledge base not included in zip
4. **Missing dependencies** - No requirements.txt
5. **Invalid API keys** - Placeholder values in .env
6. **No error handling** - Silent failures on API calls
7. **No logging** - Impossible to debug issues
8. **Empty Pinecone index** - Could be zero vectors if never ingested

### Files Created/Modified

#### New Files Created:
- `requirements.txt` - All Python dependencies
- `api.py` - Flask API with 6 endpoints
- `retrieval.py` - RAG pipeline with logging
- `debug.py` - Diagnostic tool (11-phase validation)
- `test_suite.py` - Comprehensive test suite
- `DEBUGGING_REPORT.txt` - Detailed analysis

#### Files Not Modified (Already Correct):
- `main.py` - Ingestion pipeline ✓
- `jsonreader.py` - JSON loader ✓
- `chunker.py` - Text chunking ✓
- `embedding.py` - Embedding generation ✓
- `vector.py` - Pinecone storage ✓

---

## 🚀 Quick Start (5 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

**Verify:**
```bash
python3 -c "from pinecone import Pinecone; from openai import OpenAI; print('✓ All dependencies installed')"
```

### Step 2: Set Real API Keys in `.env`

Edit `.env` and replace placeholder values:

```env
OPENAI_API_KEY="sk-proj-..."          # Your real OpenAI API key
PINECONE_API_KEY="pc-..."             # Your real Pinecone API key
PINECONE_INDEX_NAME="student-welfare-rag"
GROQ_API_KEY="your-groq-api-key-here" # Optional
```

**Get API Keys:**
- OpenAI: https://platform.openai.com/api-keys
- Pinecone: https://app.pinecone.io/

### Step 3: Add JSON Knowledge Base

Create the `files/` directory and add your knowledge base:

```bash
mkdir -p files
cp /path/to/WelfareSchemeNavigator_RAG_v2.json files/
```

**Verify:**
```bash
ls -la files/WelfareSchemeNavigator_RAG_v2.json
```

### Step 4: Run Diagnostic Tool

```bash
python debug.py
```

This will validate:
- ✓ API keys are set (not placeholders)
- ✓ JSON file exists and is valid
- ✓ Python dependencies installed
- ✓ OpenAI API connection
- ✓ Pinecone API connection
- ✓ Index stats (vector count, dimensions)

### Step 5: Ingest Documents (First Time Only)

```bash
python main.py
```

**Output:**
```
Loaded 50 records
Created 50 chunks
Embeddings generated
Stored in Pinecone
```

**Verify in Pinecone:**
```bash
python debug.py
# Look for: "Vector count: 50" (or your document count)
```

---

## 🔧 Usage

### Option A: Use Flask API (Recommended)

Start the API server:
```bash
python api.py
```

**Server runs at:** `http://localhost:5000`

#### Health Check
```bash
curl http://localhost:5000/health
```

#### Query Endpoint (Full RAG)
```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What welfare schemes exist for students?",
    "top_k": 5,
    "generate_response": true
  }'
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "query": "What welfare schemes exist for students?",
    "num_results": 5,
    "retrieved_documents": [
      {
        "id": "chunk-0",
        "text": "...",
        "score": 0.89
      }
    ],
    "response": "Based on the retrieved context, here are welfare schemes for students..."
  }
}
```

#### Retrieve Only (No LLM)
```bash
curl -X POST http://localhost:5000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "scholarships", "top_k": 3}'
```

#### Ingest Documents
```bash
curl -X POST http://localhost:5000/ingest
```

#### Get Index Stats
```bash
curl http://localhost:5000/debug
```

#### Get Configuration
```bash
curl http://localhost:5000/config
```

---

### Option B: Use Python Directly

```python
from retrieval import query_rag

result = query_rag(
    query="What welfare schemes exist?",
    top_k=5,
    generate_response_flag=True
)

print("Retrieved documents:", result['num_results'])
print("Response:", result['response'])
```

---

## 🧪 Testing

### Run Full Test Suite
```bash
python test_suite.py
```

**Tests performed:**
1. Environment variables validation
2. JSON knowledge base check
3. Dependencies verification
4. OpenAI API connectivity
5. Pinecone API connectivity
6. Ingestion pipeline
7. Retrieval pipeline
8. LLM response generation
9. Flask API endpoints

**Output:**
```
TEST 1: ENVIRONMENT VARIABLES
✓ OpenAI API Key - Valid (starts with sk-...)
✓ Pinecone API Key - Valid (starts with pc-...)
...

TEST SUMMARY
Passed:  15
Failed:  0
Skipped: 0
✓ ALL TESTS PASSED!
```

---

## 🐛 Troubleshooting

### Issue: "No documents retrieved"

**Check 1: Is the index empty?**
```bash
python debug.py
# Look for: "Vector count: X"
# If X = 0, the index is empty
```

**Fix: Ingest documents**
```bash
python main.py
```

### Issue: "Pinecone connection error"

**Check 1: Is the API key valid?**
```bash
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
key = os.getenv('PINECONE_API_KEY')
print(f'Key: {key[:20]}...')
print('Valid' if 'pc-' in key else 'INVALID - Still placeholder?')
"
```

**Fix: Set real key in .env**

### Issue: "OpenAI API error: 401 Unauthorized"

**Check: Is the API key valid?**
```bash
python -c "
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
response = client.embeddings.create(input='test', model='text-embedding-3-small')
print('✓ Valid')
"
```

**Fix: Replace key in .env with real OpenAI key**

### Issue: "ModuleNotFoundError: No module named 'pinecone'"

**Fix: Install dependencies**
```bash
pip install -r requirements.txt
```

### Issue: "JSON file not found"

**Fix: Create files/ directory and add JSON**
```bash
mkdir -p files
cp /path/to/WelfareSchemeNavigator_RAG_v2.json files/
```

---

## 📊 API Endpoints Summary

| Endpoint | Method | Purpose | Parameters |
|----------|--------|---------|-----------|
| `/health` | GET | Health check | None |
| `/config` | GET | Get config | None |
| `/debug` | GET | Debug info | None |
| `/query` | POST | Full RAG query | query, top_k, generate_response |
| `/retrieve` | POST | Just retrieve | query, top_k |
| `/ingest` | POST | Ingest documents | None |
| `/ingest/status` | GET | Ingestion status | None |

---

## 🔐 Security Notes

⚠️ **DO NOT commit `.env` to version control** - It contains API keys

Add to `.gitignore`:
```
.env
.env.local
*.pyc
__pycache__/
```

---

## 📈 Performance Tips

1. **Batch Queries:** Send multiple queries in one request
2. **Cache Results:** Store frequently asked questions
3. **Tune top_k:** Use smaller values (3-5) for faster retrieval
4. **Index Optimization:** Regular Pinecone maintenance
5. **Monitor Costs:** Track API usage for OpenAI and Pinecone

---

## 🔧 Configuration

### Embedding Model
Currently uses: `text-embedding-3-small` (1536 dimensions)

To switch to NVIDIA:
1. Get NVIDIA NIM API key
2. Set `NVIDIA_API_KEY` in .env
3. Restart application (will auto-detect)

### LLM Model
Currently uses: `gpt-3.5-turbo`

To change in `retrieval.py`:
```python
def generate_response(..., model: str = "gpt-4"):
    ...
```

### Vector Database
Pinecone is configured with:
- Index: `student-welfare-rag`
- Dimension: 1536
- Metric: cosine

---

## 📚 File Structure

```
project/
├── main.py                    # Ingestion pipeline
├── api.py                     # Flask API server
├── retrieval.py              # RAG query pipeline
├── embedding.py              # Embedding generation
├── vector.py                 # Pinecone storage
├── chunker.py                # Text chunking
├── jsonreader.py             # JSON loading
├── requirements.txt          # Dependencies
├── .env                       # Configuration (API keys)
├── debug.py                  # Diagnostic tool
├── test_suite.py            # Test suite
├── DEBUGGING_REPORT.txt     # Detailed analysis
├── README.md                 # This file
└── files/                    # Knowledge base directory
    └── WelfareSchemeNavigator_RAG_v2.json
```

---

## 🚨 Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| No documents retrieved | Empty Pinecone index | Run `python main.py` |
| API key error | Placeholder values | Update .env with real keys |
| Module not found | Missing dependencies | Run `pip install -r requirements.txt` |
| JSON not found | Missing files/ directory | Create files/ and add JSON |
| Slow queries | Large top_k value | Reduce top_k (3-5) |
| High costs | Too many queries | Implement caching |

---

## 📞 Support

For detailed debugging:
1. Run `python debug.py` - Check all components
2. Run `python test_suite.py` - Validate system
3. Check `DEBUGGING_REPORT.txt` - Full analysis
4. Review Flask logs - Check api.py output

---

## ✅ Verification Checklist

Before going to production:

- [ ] API keys set in .env (not placeholders)
- [ ] JSON file exists in files/ directory
- [ ] Dependencies installed (pip install -r requirements.txt)
- [ ] debug.py shows all green checks
- [ ] test_suite.py shows all tests passing
- [ ] Main.py has been run to ingest documents
- [ ] Pinecone index has vectors (vector count > 0)
- [ ] Flask API starts without errors
- [ ] /query endpoint returns results with scores
- [ ] Retrieved documents have non-zero similarity scores

---

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Set API keys
3. ✅ Add JSON file
4. ✅ Run debug.py
5. ✅ Ingest documents (python main.py)
6. ✅ Start API (python api.py)
7. ✅ Connect frontend to http://localhost:5000/query

Your RAG chatbot is now ready to use!

---

**Last Updated:** June 16, 2026
**Version:** 1.0
