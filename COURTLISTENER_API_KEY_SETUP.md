# 🔑 CourtListener API Key Setup

## 📍 Where to Add Your API Key

**Location:** `backend/.env` file

---

## 🚀 Quick Setup

### Step 1: Get Your API Token

From the CourtListener API documentation you're viewing:

1. **Register/Login** at: https://www.courtlistener.com/api/
2. Go to **Account** → **API** section
3. Click **"Generate Token"**
4. Copy your token (it will look like: `56fbab48d4ff06e40e7f53aea5df7b449a7f864e`)

### Step 2: Add to `.env` File

Open or create `backend/.env` file and add:

```env
COURT_LISTENER_TOKEN=56fbab48d4ff06e40e7f53aea5df7b449a7f864e
```

**Important:** Replace `56fbab48d4ff06e40e7f53aea5df7b449a7f864e` with YOUR actual token!

---

## 📝 Complete Example

Your `backend/.env` file should look like this:

```env
# CourtListener API (for real US case law)
COURT_LISTENER_TOKEN=56fbab48d4ff06e40e7f53aea5df7b449a7f864e
COURT_LISTENER_BASE=https://www.courtlistener.com/api/rest/v4
```

---

## ✅ How It's Used in Code

The API key is automatically read from `.env` and used in:

**File:** `backend/app/services/court_listener.py`

```python
# The service reads from config
self.api_token = settings.COURT_LISTENER_TOKEN

# Used in API requests like this:
headers={"Authorization": f"Token {self.api_token}"}
```

This matches the format shown in the CourtListener docs:
```bash
--header 'Authorization: Token 56fbab48d4ff06e40e7f53aea5df7b449a7f864e'
```

---

## 🧪 Test Your API Key

After adding the token to `.env`:

1. **Restart backend:**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Test with curl:**
   ```bash
   curl -X POST http://localhost:8000/api/demo/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "slip and fall Texas",
       "jurisdiction": "us"
     }'
   ```

3. **Check response:**
   - Should include `"database_source": "CourtListener"`
   - Should include `"verified_cases": true`
   - Should have real case citations

---

## 🔍 Important Notes from CourtListener Docs

Based on the documentation you're viewing:

1. **Use `html_with_citations` field** (not `plain_text`)
   - ✅ Already updated in the code
   - This field has citations linked and is most reliable

2. **Opinion URLs use `cluster_id`** (not `opinion_id`)
   - The code handles this correctly

3. **Authorization format:**
   ```
   Authorization: Token YOUR_TOKEN_HERE
   ```
   - ✅ Already implemented correctly

---

## 📂 File Structure

```
legalmindai/
└── backend/
    ├── .env              ← ADD YOUR KEY HERE
    ├── .env.example      ← Template (already created)
    └── app/
        └── services/
            └── court_listener.py  ← Uses the key from .env
```

---

## 🆘 Troubleshooting

**Issue:** "CourtListener API token not configured"
- **Fix:** Check `backend/.env` file exists
- **Fix:** Verify token is on one line (no line breaks)
- **Fix:** Restart backend after adding token

**Issue:** "401 Unauthorized" errors
- **Fix:** Verify token is correct (copy from CourtListener account)
- **Fix:** Check for extra spaces in `.env` file
- **Fix:** Ensure token starts with no quotes (just the token value)

**Issue:** Backend not reading `.env`
- **Fix:** File must be named exactly `.env` (not `.env.txt`)
- **Fix:** File must be in `backend/` directory
- **Fix:** Restart backend after changes

---

## 📋 Quick Checklist

- [ ] Registered at courtlistener.com/api
- [ ] Generated API token
- [ ] Created `backend/.env` file
- [ ] Added `COURT_LISTENER_TOKEN=your_token_here`
- [ ] Restarted backend
- [ ] Tested with a query
- [ ] Verified response includes `database_source: "CourtListener"`

---

**Location:** `backend/.env` file  
**Field Name:** `COURT_LISTENER_TOKEN`  
**Format:** `COURT_LISTENER_TOKEN=your_token_here` (no quotes needed)
