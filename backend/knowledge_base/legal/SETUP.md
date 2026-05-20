# Legal Knowledge Base Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install langchain langchain-openai pinecone-client tiktoken
```

### 2. Verify Environment Variables

Make sure your `backend/.env` has:

```bash
OPENAI_API_KEY=sk-proj-...
PINECONE_API_KEY=your-pinecone-key
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=attorney-legal-kb
```

### 3. Verify Pinecone Index

Ensure your Pinecone index is created with:
- **Name**: `attorney-legal-kb`
- **Dimensions**: `1536` (for ada-002 embeddings)
- **Metric**: `cosine`

### 4. Run Ingestion

```bash
cd backend
python scripts/ingest_legal_kb.py
```

**Expected Output:**
```
Found 4 documents to ingest
Using namespace: public

[1/4] Processing: practice_areas.md
✓ Indexed: practice_areas.md (25 chunks)

[2/4] Processing: attorney_bios.md
✓ Indexed: attorney_bios.md (18 chunks)

[3/4] Processing: faqs.md
✓ Indexed: faqs.md (32 chunks)

[4/4] Processing: legal_processes.md
✓ Indexed: legal_processes.md (28 chunks)

==================================================
✅ Ingestion successful!
   Documents: 4
   Total chunks: ~103
   Namespace: public
==================================================
```

### 5. Test RAG System

```bash
python scripts/test_rag.py
```

**Expected Output:**
```
######################################################################
# RAG System Test Suite
# Namespace: public
######################################################################

Running 12 test queries...

======================================================================
Query: What practice areas does your firm handle?
======================================================================

Answer:
Our firm specializes in two main practice areas: Personal Injury Law and Family Law...

Confidence: 85.00%
Response Time: 1234ms

Citations (5):
  1. Practice Areas
     Source: knowledge_base
     Relevance Score: 0.892
...
```

## Knowledge Base Files

The knowledge base includes 4 markdown files:

1. **practice_areas.md** - Detailed information about Personal Injury and Family Law practice areas
2. **attorney_bios.md** - Bios for Michael Smith (PI) and Sarah Johnson (Family Law)
3. **faqs.md** - Common legal questions and answers
4. **legal_processes.md** - Step-by-step legal process explanations

## Adding More Documents

1. Place markdown files in `backend/knowledge_base/legal/` or subdirectories
2. Run ingestion script again:
   ```bash
   python scripts/ingest_legal_kb.py
   ```
3. The script will process all `.md` files it finds

## Troubleshooting

### Import Errors
```bash
# Make sure you're in the backend directory
cd backend
# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate     # Linux/Mac
```

### Pinecone Connection Fails
- Verify API key is correct
- Check environment parameter matches your Pinecone region
- Ensure index name matches exactly

### No Documents Found
- Check file paths are correct
- Ensure files have `.md` extension
- Verify files are in `backend/knowledge_base/legal/` directory

### Low Quality Answers
- Add more relevant documents to knowledge base
- Improve document structure and clarity
- Consider adjusting chunk size in `rag_service.py`

## Next Steps

1. **Add Real Documents**: Replace sample files with actual legal documents
2. **Test Queries**: Use `test_rag.py` to verify answer quality
3. **Integrate with Frontend**: Connect RAG to your demo query endpoint
4. **Monitor Performance**: Track confidence scores and response times
