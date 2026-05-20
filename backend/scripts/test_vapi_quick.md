# Quick VAPI Test (5 Minutes)

## Fast Test Without Full Setup

### Option 1: Use VAPI Dashboard Test Call

1. Go to VAPI Dashboard → Assistants → Your Assistant
2. Click "Test Call" button
3. Enter your phone number
4. Click "Call"
5. Answer when called
6. Test basic conversation

### Option 2: Direct Phone Call

1. **Dial your VAPI number**: `+1XXXXXXXXXX` (from `.env`)
2. **When AI answers**, say:
   - "What practice areas do you handle?"
   - "I need a personal injury lawyer"
   - "How much does a consultation cost?"

3. **Verify**:
   - AI responds naturally
   - Functions are called (check VAPI dashboard)
   - Backend receives webhooks (check terminal)

### Option 3: Simulate Function Calls

```bash
cd backend
python scripts/test_vapi.py
```

This tests the backend functions without making actual calls.

## Troubleshooting Quick Fixes

**No Answer**: Check phone number is linked to assistant in VAPI dashboard

**AI Doesn't Understand**: Check assistant model is GPT-4 and temperature is 0.7

**Functions Not Called**: Verify function definitions in assistant config match backend

**Backend Not Receiving**: Check webhook URL in VAPI dashboard matches your backend
