# 📁 How to View/Edit Your .env File

## ✅ Your API Key is Already Added!

Your CourtListener API key has been added to:
**`backend/.env`**

---

## 🔍 How to View the File

### Option 1: VS Code / Cursor
1. In VS Code/Cursor, press `Ctrl+P` (or `Cmd+P` on Mac)
2. Type: `backend/.env`
3. Press Enter
4. You should see your file with:
   ```
   COURT_LISTENER_TOKEN=56fbab48d4ff06e40e7f53aea5df7b449a7f864e
   ```

### Option 2: File Explorer (Windows)
1. Navigate to: `C:\Users\HCSUSER\OneDrive\Desktop\legalmindai\backend\`
2. You might not see `.env` because it's a hidden file
3. In File Explorer, go to **View** → Check **"Hidden items"**
4. Now you'll see `.env` file
5. Right-click → **Open with** → **Notepad** or **VS Code**

### Option 3: Command Line
```powershell
# View the file
cd C:\Users\HCSUSER\OneDrive\Desktop\legalmindai\backend
notepad .env

# Or view in terminal
Get-Content .env
```

---

## ✅ Verify Your API Key is There

The file should contain:
```env
COURT_LISTENER_TOKEN=56fbab48d4ff06e40e7f53aea5df7b449a7f864e
```

---

## 🚀 Next Steps

1. **Restart your backend** (if it's running):
   ```bash
   # Stop current backend (Ctrl+C)
   # Then restart:
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Test it:**
   ```bash
   curl -X POST http://localhost:8000/api/demo/query \
     -H "Content-Type: application/json" \
     -d '{"query": "slip and fall Texas", "jurisdiction": "us"}'
   ```

3. **Check response:**
   - Should include `"database_source": "CourtListener"`
   - Should include `"verified_cases": true`

---

## 📝 Add Other API Keys

You can add more keys to the same `.env` file:

```env
# CourtListener (already added ✅)
COURT_LISTENER_TOKEN=56fbab48d4ff06e40e7f53aea5df7b449a7f864e

# Anthropic Claude (for rationalisation)
ANTHROPIC_API_KEY=sk-ant-api03-...

# OpenAI (for RAG)
OPENAI_API_KEY=sk-...

# Pinecone (for vector database)
PINECONE_API_KEY=...
```

---

**Your API key is saved!** The file is at:
`C:\Users\HCSUSER\OneDrive\Desktop\legalmindai\backend\.env`
