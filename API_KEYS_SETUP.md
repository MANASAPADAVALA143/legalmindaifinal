# 🔑 API Keys Setup Guide

## 📍 Where to Add API Keys

**Location:** `backend/.env` file

If the file doesn't exist, create it in the `backend/` directory.

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Create `.env` File

```bash
cd backend
# Copy the example file
cp .env.example .env

# Or create new file
touch .env
```

### Step 2: Add Your API Keys

Open `backend/.env` in your text editor and add your keys:

```env
# REQUIRED FOR RATIONALISATION ENGINE
ANTHROPIC_API_KEY=sk-ant-api03-YOUR_KEY_HERE
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# REQUIRED FOR REAL CASE LAW
COURT_LISTENER_TOKEN=your_courtlistener_token_here
INDIAN_KANOON_API_KEY=your_indiankanoon_key_here

# REQUIRED FOR RAG
OPENAI_API_KEY=sk-YOUR_KEY_HERE
PINECONE_API_KEY=your_pinecone_key_here
```

---

## 🔑 How to Get Each API Key

### 1. Anthropic Claude (Rationalisation Engine)

**Required for:** Legal rationalisation engine

1. Go to: https://console.anthropic.com/
2. Sign up or log in
3. Click "API Keys" in sidebar
4. Click "Create Key"
5. Copy the key (starts with `sk-ant-api03-`)
6. Add to `.env`:
   ```env
   ANTHROPIC_API_KEY=sk-ant-api03-...
   ```

**Cost:** Pay-as-you-go (~$0.01-0.03 per query)

---

### 2. CourtListener (US Case Law)

**Required for:** Real US case law database (4+ million cases)

1. Go to: https://www.courtlistener.com/api/
2. Click "Register" (free account)
3. Verify your email
4. Log in and go to "Account" → "API" section
5. Click "Generate Token"
6. Copy the token
7. Add to `.env`:
   ```env
   COURT_LISTENER_TOKEN=your_token_here
   ```

**Cost:** FREE (with rate limits)

---

### 3. IndianKanoon (India Case Law)

**Required for:** Real India case law database

1. Go to: https://api.indiankanoon.org
2. Register for free API access
3. Get your API key
4. Add to `.env`:
   ```env
   INDIAN_KANOON_API_KEY=your_api_key_here
   ```

**Cost:** FREE (with rate limits)

---

### 4. OpenAI (RAG System)

**Required for:** Embeddings and text generation

1. Go to: https://platform.openai.com/api-keys
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. Add to `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   ```

**Cost:** Pay-as-you-go

---

### 5. Pinecone (Vector Database)

**Required for:** Storing document embeddings

1. Go to: https://app.pinecone.io/
2. Sign up (free tier available)
3. Create a project
4. Go to "API Keys"
5. Copy your API key
6. Add to `.env`:
   ```env
   PINECONE_API_KEY=your_key_here
   PINECONE_ENVIRONMENT=gcp-starter
   PINECONE_INDEX_NAME=legalmind-rag
   ```

**Cost:** FREE tier available (1 pod, 1 project)

---

## ✅ Minimum Required Keys for Testing

To test the rationalisation engine with real case law, you need at least:

```env
# Rationalisation Engine
ANTHROPIC_API_KEY=sk-ant-api03-...

# Real Case Law (choose one or both)
COURT_LISTENER_TOKEN=...        # For US cases
INDIAN_KANOON_API_KEY=...       # For India cases

# RAG System (if you want to use RAG fallback)
OPENAI_API_KEY=sk-...
PINECONE_API_KEY=...
```

---

## 🧪 Test Your Keys

After adding keys, restart your backend:

```bash
cd backend
# If using uvicorn
uvicorn app.main:app --reload

# If using Docker
docker-compose restart backend
```

Then test with:

```bash
curl -X POST http://localhost:8000/api/demo/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "slip and fall Texas",
    "jurisdiction": "us"
  }'
```

If keys are correct, you should see:
- `database_source: "CourtListener"` (if US)
- `verified_cases: true`
- Real case citations

---

## 🔒 Security Notes

1. **Never commit `.env` to Git**
   - `.env` should be in `.gitignore`
   - Only commit `.env.example`

2. **Keep keys secret**
   - Don't share `.env` file
   - Don't paste keys in chat/email
   - Rotate keys if exposed

3. **Use different keys for production**
   - Development keys in local `.env`
   - Production keys in hosting platform (Railway, Render, etc.)

---

## 📝 Complete `.env` Template

See `backend/.env.example` for all available environment variables.

---

## 🆘 Troubleshooting

**Issue:** "ANTHROPIC_API_KEY not configured"
- **Fix:** Check `.env` file exists in `backend/` directory
- **Fix:** Verify key starts with `sk-ant-api03-`
- **Fix:** Restart backend after adding key

**Issue:** "CourtListener API token not configured"
- **Fix:** Register at courtlistener.com/api
- **Fix:** Generate token in Account → API section
- **Fix:** Copy token exactly (no extra spaces)

**Issue:** Backend not reading `.env` file
- **Fix:** Ensure file is named exactly `.env` (not `.env.txt`)
- **Fix:** Ensure file is in `backend/` directory
- **Fix:** Restart backend after changes

---

**Location:** `backend/.env` file (create if it doesn't exist)
