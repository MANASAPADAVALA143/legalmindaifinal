# 🚀 Quick Start Guide - LegalMind AI

## 📍 How to Start the Application

### Step 1: Start Backend (FastAPI)

**Option A: Using Docker (Recommended)**
```bash
cd backend
docker-compose up --build
```

**Option B: Manual Start**
```bash
cd backend

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start server
uvicorn app.main:app --reload
```

**Backend will run at:** `http://localhost:8000`
**API Docs:** `http://localhost:8000/docs`

---

### Step 2: Start Frontend (React/Vite)

**Open a NEW terminal window:**

```bash
# Navigate to project root
cd C:\Users\HCSUSER\OneDrive\Desktop\legalmindai

# Install dependencies (if not done)
npm install

# Start dev server
npm run dev
```

**Frontend will run at:** `http://localhost:5173`

---

## 🎯 Access Points

### 1. Landing Page
**URL:** `http://localhost:5173/`

**Features:**
- Hero section with demo
- Features showcase
- Interactive Demo (with US/India market toggle)
- How It Works
- Testimonials
- FAQ
- Pricing link

---

### 2. Dashboard (Protected - Requires Login)
**URL:** `http://localhost:5173/dashboard`

**How to Access:**
1. Go to landing page: `http://localhost:5173/`
2. Click **"Sign In"** button (top right or hero section)
3. Or go directly to: `http://localhost:5173/login`

**Dashboard Features:**
- Overview/Analytics (KPIs, charts)
- Call Logs
- Knowledge Base Management
- Settings
- Billing & Subscription

---

### 3. Login Page
**URL:** `http://localhost:5173/login`

**Test Credentials:**
You need to register first:
1. Go to: `http://localhost:5173/signup`
2. Create an account
3. Then login at: `http://localhost:5173/login`

---

### 4. Sign Up Page
**URL:** `http://localhost:5173/signup`

**Create your account here to access the dashboard.**

---

### 5. Pricing Page
**URL:** `http://localhost:5173/pricing`

**Features:**
- US Market plans ($497-$1,497/month)
- India Market plans (₹2,999-₹14,999/month)
- Market toggle
- Billing cycle toggle (Monthly/Yearly)

---

## 🗺️ Complete Route Map

```
Public Routes:
├── /                    → Landing Page
├── /login              → Login Page
├── /signup             → Sign Up Page
└── /pricing            → Pricing Page

Protected Routes (Require Login):
├── /dashboard          → Main Dashboard
│   ├── Overview        → KPIs, Analytics
│   ├── Call Logs       → VAPI call history
│   ├── Documents       → Knowledge Base
│   ├── Settings        → Firm settings
│   └── Billing         → Subscription management
└── /settings           → Settings Page
```

---

## 🧪 Quick Test Flow

### 1. Test Landing Page
```
1. Open: http://localhost:5173/
2. Scroll to "Interactive Demo" section
3. Select "US Market" or "India Market"
4. Click a sample query
5. See rationalisation results
```

### 2. Test Dashboard
```
1. Go to: http://localhost:5173/signup
2. Register with:
   - Email: test@lawfirm.com
   - Password: TestPass123!
   - Firm Name: Test Law Firm
3. After registration, you'll be redirected to dashboard
4. Or manually go to: http://localhost:5173/dashboard
```

---

## 🔧 Troubleshooting

### Backend Not Starting

**Error:** `ModuleNotFoundError` or import errors
```bash
cd backend
pip install -r requirements.txt
```

**Error:** Database connection error
```bash
# Check if PostgreSQL is running
# Update DATABASE_URL in backend/.env
```

**Error:** Port 8000 already in use
```bash
# Kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or change port in uvicorn command:
uvicorn app.main:app --reload --port 8001
```

### Frontend Not Starting

**Error:** `ERR_INSUFFICIENT_RESOURCES`
```bash
# Clear Vite cache
Remove-Item -Recurse -Force node_modules\.vite -ErrorAction SilentlyContinue

# Restart dev server
npm run dev
```

**Error:** Port 5173 already in use
```bash
# Kill process or change port in vite.config.ts
```

### Can't Access Dashboard

**Issue:** Redirected to login
- **Solution:** You need to sign up first at `/signup`
- Then login at `/login`
- Dashboard is protected and requires authentication

---

## 📋 Startup Checklist

Before starting, ensure:

- [ ] Backend `.env` file exists with API keys
- [ ] PostgreSQL is running (if using local DB)
- [ ] Redis is running (if using local Redis)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)

---

## 🎯 Quick Commands Reference

```bash
# Start Backend
cd backend
uvicorn app.main:app --reload

# Start Frontend (in new terminal)
npm run dev

# Check Backend Health
curl http://localhost:8000/api/health

# View API Docs
# Open: http://localhost:8000/docs
```

---

## 📍 Dashboard Location

**Dashboard URL:** `http://localhost:5173/dashboard`

**To Access:**
1. **Sign Up:** `http://localhost:5173/signup`
2. **Login:** `http://localhost:5173/login`
3. **Dashboard:** `http://localhost:5173/dashboard` (auto-redirects after login)

**Dashboard Sections:**
- **Overview** (default) - KPIs, analytics, charts
- **Billing** - Subscription management, invoices
- **Call Logs** - VAPI call history
- **Documents** - Knowledge base management
- **Settings** - Firm profile, integrations

---

**Start both servers and visit `http://localhost:5173` to see your landing page!** 🚀
