# VAPI Call Testing Guide

## Prerequisites

1. **VAPI Setup Complete**:
   - VAPI API key configured in `.env`
   - Phone number purchased and linked to assistant
   - Webhook URL configured (use ngrok for local testing)
   - Assistant created and configured

2. **Backend Running**:
   ```bash
   cd backend
   .\venv\Scripts\Activate.ps1  # Windows
   uvicorn app.main:app --reload --port 8000
   ```

3. **Webhook Tunnel** (for local testing):
   ```bash
   # Install ngrok: https://ngrok.com/download
   ngrok http 8000
   # Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
   # Add to VAPI Dashboard → Settings → Webhooks → https://abc123.ngrok.io/api/vapi/webhook
   ```

## Test Call Flow

### Step 1: Prepare Your Phone
- Use a phone number that can receive calls
- Ensure you're in a quiet location
- Have a notepad ready to take notes

### Step 2: Make the Call
- Dial your VAPI phone number (from `.env`: `VAPI_PHONE_NUMBER`)
- Or use VAPI's test call feature in dashboard

### Step 3: Test Conversation

**Greeting Test:**
- AI should greet: "Thank you for calling [Firm Name]. How can I help you today?"
- Respond: "Hello, I need legal help"

**Practice Area Search:**
- Say: "What practice areas do you handle?"
- AI should call `search_practice_areas()` function
- Should mention Personal Injury and Family Law

**Lawyer Availability:**
- Say: "I need a personal injury lawyer. Are they available?"
- AI should call `check_lawyer_availability()` function
- Should provide available time slots

**Case Qualification:**
- Say: "I was in a car accident 2 weeks ago. Can you help?"
- AI should call `qualify_case()` function
- Should ask follow-up questions about injuries, insurance, etc.

**Knowledge Base Search:**
- Say: "How much does a consultation cost?"
- AI should call `search_knowledge_base()` function
- Should provide answer from ingested documents

**Appointment Booking:**
- Say: "I'd like to schedule a consultation"
- AI should call `book_consultation()` function
- Should collect: name, phone, preferred date/time
- Should confirm appointment details

### Step 4: Verify Backend Logs

Check your backend terminal for:
- Webhook events received
- Function calls logged
- Database entries created (call logs, appointments)

### Step 5: Check Database

```bash
# Connect to database
psql -U postgres -d attorneyai

# Check call logs
SELECT * FROM call_logs ORDER BY created_at DESC LIMIT 5;

# Check appointments
SELECT * FROM appointments ORDER BY created_at DESC LIMIT 5;
```

## Expected Behavior

### ✅ Success Indicators:
- AI answers naturally and professionally
- Functions are called correctly
- Call transcript is stored in database
- Appointment is created (if booked)
- Webhook events are received in backend

### ❌ Common Issues:

**Issue: "I didn't understand that"**
- **Fix**: Check function definitions in VAPI dashboard
- Verify backend webhook is receiving requests
- Check function response format

**Issue: Functions not being called**
- **Fix**: Verify function definitions match VAPI assistant config
- Check webhook URL is correct
- Ensure backend `/api/vapi/webhook` endpoint is working

**Issue: No transcript in database**
- **Fix**: Check `call-ended` webhook is being received
- Verify database connection
- Check encryption key is set (for transcript encryption)

**Issue: Call drops immediately**
- **Fix**: Check VAPI phone number is properly linked
- Verify assistant is active
- Check VAPI account has credits

## Test Scenarios

### Scenario 1: New Lead - Personal Injury
```
You: "I was injured in a car accident"
AI: [Calls qualify_case] → Asks about injuries, date, insurance
AI: [Calls check_lawyer_availability] → Offers appointment times
You: "Yes, I'd like to book"
AI: [Calls book_consultation] → Collects info, confirms
```

### Scenario 2: Practice Area Inquiry
```
You: "What types of cases do you handle?"
AI: [Calls search_practice_areas] → Lists practice areas
You: "Tell me about family law"
AI: [Calls search_knowledge_base] → Provides detailed info
```

### Scenario 3: Urgent Case
```
You: "This is urgent, I need help immediately"
AI: [Calls qualify_case with urgency flag] → Escalates to human
AI: "Let me connect you with an attorney right away"
```

## Debugging

### Check VAPI Dashboard:
- Go to VAPI Dashboard → Calls
- View call recording and transcript
- Check function call logs
- Review errors

### Check Backend Logs:
```bash
# Watch logs in real-time
tail -f logs/app.log  # If logging to file
# Or check terminal output
```

### Test Webhook Manually:
```bash
# Use curl to test webhook
curl -X POST http://localhost:8000/api/vapi/webhook \
  -H "Content-Type: application/json" \
  -H "x-vapi-signature: test" \
  -d '{
    "type": "call-started",
    "call": {
      "id": "test-123",
      "phoneNumber": "+1234567890"
    }
  }'
```

## Next Steps After Testing

1. **Review Call Quality**: Listen to recordings
2. **Optimize Prompts**: Adjust assistant prompts based on conversations
3. **Add More Functions**: Expand capabilities as needed
4. **Monitor Performance**: Track call duration, conversion rate
5. **A/B Testing**: Test different greetings and responses
