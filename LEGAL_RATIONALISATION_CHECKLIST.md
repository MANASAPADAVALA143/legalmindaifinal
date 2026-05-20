# ✅ Legal Rationalisation Engine - Verification Checklist

## 🔍 Current Status Check

### ✅ Backend Implementation
- [x] **Rationalisation Service** (`backend/app/services/rationalisation_service.py`)
  - ✅ US system prompt configured
  - ✅ India system prompt configured (bilingual)
  - ✅ Claude API integration with httpx
  - ✅ Structured parsing (conclusion, reasoning, strategy, risks, citations)
  - ✅ Confidence extraction from conclusion text

- [x] **Demo Endpoint** (`backend/app/api/routes/demo.py`)
  - ✅ Accepts `query` and `jurisdiction` parameters
  - ✅ Retrieves cases using RAG service
  - ✅ Calls rationalisation engine
  - ✅ Returns structured analysis
  - ✅ Fallback handling if rationalisation fails

- [x] **Configuration** (`backend/app/core/config.py`)
  - ✅ `ANTHROPIC_API_KEY` environment variable
  - ✅ `CLAUDE_MODEL` set to `claude-3-5-sonnet-20241022`

### ✅ Frontend Implementation
- [x] **LegalAnalysis Component** (`src/components/LegalAnalysis.tsx`)
  - ✅ Verdict box with conclusion and confidence
  - ✅ Expandable reasoning steps
  - ✅ Green strategy box
  - ✅ Amber risk box
  - ✅ Dark citations box
  - ✅ PDF export button (placeholder)
  - ✅ Full analysis toggle

- [x] **API Service** (`src/services/api.ts`)
  - ✅ `demoQuery()` accepts `jurisdiction` parameter
  - ✅ Sends `query` and `jurisdiction` to backend

- [x] **App Integration** (`src/App.tsx`)
  - ✅ Market selector (US/India) in demo section
  - ✅ Separate demo queries for US and India
  - ✅ `LegalAnalysisDisplay` component integrated
  - ✅ Falls back to old format if no rationalisation data

### ✅ Type Definitions
- [x] **API Types** (`src/types/api.ts`)
  - ✅ `DemoQueryResponse` includes rationalisation fields
  - ✅ `conclusion`, `reasoning`, `strategy`, `risks`, `citations`

---

## 🚨 Required Setup Steps

### Step 1: Add Anthropic API Key
**File:** `backend/.env`

```env
ANTHROPIC_API_KEY=sk-ant-api03-...
CLAUDE_MODEL=claude-3-5-sonnet-20241022
```

**How to get:**
1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create new key
5. Copy and paste to `.env`

### Step 2: Verify Backend is Running
```bash
cd backend
# Check if .env has the key
cat .env | grep ANTHROPIC

# Restart backend
# If using uvicorn:
uvicorn app.main:app --reload

# If using Docker:
docker-compose restart backend
```

### Step 3: Test API Endpoint
```bash
# Test US query
curl -X POST http://localhost:8000/api/demo/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Client slipped on wet floor in Texas grocery store. Can we sue?",
    "jurisdiction": "us"
  }'

# Test India query
curl -X POST http://localhost:8000/api/demo/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Can we get anticipatory bail for Section 302 IPC?",
    "jurisdiction": "in"
  }'
```

**Expected Response:**
```json
{
  "query": "...",
  "conclusion": "STRONG CASE ✅",
  "confidence": 84,
  "reasoning": ["Step 1: ...", "Step 2: ..."],
  "strategy": ["File under...", "Subpoena..."],
  "risks": ["Defense will argue..."],
  "citations": ["Case v. State (2023)", ...],
  "jurisdiction": "us",
  "demo": true
}
```

---

## 🧪 Test Queries

### US Market Tests

**Test 1: Premises Liability**
```
Query: "My client slipped on wet floor in Texas grocery store. No warning sign posted. Strong case?"
Expected: Conclusion with confidence, step-by-step reasoning, strategy, risks
```

**Test 2: Contract Law**
```
Query: "What are the requirements for a valid contract in Texas?"
Expected: Legal standards, elements, case citations
```

**Test 3: Personal Injury**
```
Query: "Can we get punitive damages in a personal injury case?"
Expected: Analysis of punitive damages eligibility, precedents
```

### India Market Tests

**Test 1: Anticipatory Bail**
```
Query: "Client wants anticipatory bail under Section 302 IPC. First time offender. Can we get it?"
Expected: Conclusion (likely "DIFFICULT BUT POSSIBLE"), reasoning steps, filing strategy
```

**Test 2: Section 498A**
```
Query: "Find cases related to Section 498A IPC"
Expected: Relevant cases, analysis of misuse prevention
```

**Test 3: Hindi Query**
```
Query: "Property dispute mein adverse possession ka kya rule hai Supreme Court ke according?"
Expected: Hindi/English mixed response, Supreme Court precedents
```

---

## 🐛 Common Issues & Fixes

### Issue 1: "ANTHROPIC_API_KEY not configured"
**Error:** `RuntimeError: ANTHROPIC_API_KEY not configured`

**Fix:**
1. Check `backend/.env` has `ANTHROPIC_API_KEY=sk-ant-...`
2. Restart backend server
3. Verify no typos in variable name

### Issue 2: "Failed to generate legal analysis"
**Error:** `Failed to generate legal analysis: ...`

**Possible Causes:**
- Invalid API key
- API key doesn't have credits
- Network issue
- Claude API rate limit

**Fix:**
1. Verify API key is valid at console.anthropic.com
2. Check account has credits
3. Check backend logs for detailed error
4. Wait and retry (rate limit)

### Issue 3: Empty or generic analysis
**Symptom:** Analysis shows but is too generic

**Fix:**
1. Check RAG retrieved cases (should have 3-5 cases)
2. Improve system prompts in `rationalisation_service.py`
3. Add more context to retrieved cases

### Issue 4: Frontend shows old format
**Symptom:** Not showing rationalisation component

**Fix:**
1. Check `demoResult.conclusion` exists
2. Verify API response includes rationalisation fields
3. Check browser console for errors
4. Verify `LegalAnalysisDisplay` is imported correctly

### Issue 5: Confidence always 0
**Symptom:** Confidence shows as 0%

**Fix:**
1. Check conclusion text includes percentage (e.g., "84%")
2. Verify regex in `_parse_analysis()` method
3. Check Claude is returning confidence in conclusion

---

## ✅ Verification Checklist

Before deploying, verify:

- [ ] `ANTHROPIC_API_KEY` is set in `backend/.env`
- [ ] Backend starts without errors
- [ ] API endpoint `/api/demo/query` responds
- [ ] US test query returns structured analysis
- [ ] India test query returns structured analysis
- [ ] Frontend displays verdict box
- [ ] Frontend displays confidence %
- [ ] Reasoning steps are expandable
- [ ] Strategy box appears (green)
- [ ] Risks box appears (amber)
- [ ] Citations appear at bottom
- [ ] Market selector works (US/India toggle)
- [ ] Demo queries change based on market

---

## 🚀 Ready to Deploy When:

✅ All checklist items pass
✅ Test queries return proper structured analysis
✅ Frontend displays all components correctly
✅ No console errors
✅ API key is valid and has credits

---

## 📝 Next Steps After Verification

1. **Deploy Backend:**
   ```bash
   # Railway/Render/etc
   railway up
   # Add ANTHROPIC_API_KEY to production env vars
   ```

2. **Deploy Frontend:**
   ```bash
   # Vercel/Netlify
   vercel deploy
   # Update VITE_API_URL to production backend
   ```

3. **Test Live:**
   - Visit `yourdomain.com`
   - Try demo queries
   - Verify rationalisation works

4. **Share:**
   - LinkedIn post with demo link
   - Upwork proposals
   - WhatsApp to prospects

---

**Status:** ✅ Code is complete and ready for API key setup!
