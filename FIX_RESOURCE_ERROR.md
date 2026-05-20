# 🔧 Fix ERR_INSUFFICIENT_RESOURCES Error

## 🚨 Problem

You're seeing `ERR_INSUFFICIENT_RESOURCES` errors in the browser console. This happens when Vite tries to load too many modules at once.

---

## ✅ Quick Fix (3 Steps)

### Step 1: Stop All Node Processes

I've already stopped them, but if you need to do it manually:

```powershell
# Stop all Node processes
Get-Process | Where-Object {$_.ProcessName -eq "node"} | Stop-Process -Force
```

### Step 2: Clear Vite Cache

```powershell
# Delete Vite cache
Remove-Item -Recurse -Force node_modules\.vite -ErrorAction SilentlyContinue
```

### Step 3: Restart Dev Server

```bash
cd frontend  # or root directory if running from root
npm run dev
```

---

## 🔍 What I Fixed

1. **Updated `vite.config.ts`:**
   - Added `optimizeDeps` to pre-bundle common dependencies
   - Added `manualChunks` to split large bundles
   - This reduces the number of files loaded at once

2. **Cleared Vite cache:**
   - Old cached modules can cause issues
   - Fresh cache will rebuild on next start

---

## 🧪 Test After Restart

1. Open browser: `http://localhost:5173`
2. Check console (F12) - should be clean
3. Try navigating to `/pricing` page
4. Should load without errors

---

## 🆘 If Still Having Issues

### Option 1: Increase Node Memory

```bash
# In package.json, update dev script:
"dev": "NODE_OPTIONS=--max-old-space-size=4096 vite"

# Or on Windows PowerShell:
$env:NODE_OPTIONS="--max-old-space-size=4096"
npm run dev
```

### Option 2: Reinstall Dependencies

```bash
# Delete node_modules and reinstall
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
npm run dev
```

### Option 3: Check for Circular Dependencies

```bash
# Install dependency checker
npm install --save-dev madge

# Check for circular deps
npx madge --circular src/
```

---

## ✅ Expected Result

After restarting:
- ✅ No `ERR_INSUFFICIENT_RESOURCES` errors
- ✅ Page loads normally
- ✅ All modules load successfully
- ✅ Console is clean

---

**Restart your dev server now and the error should be gone!** 🚀
