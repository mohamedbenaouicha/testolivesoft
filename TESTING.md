# Fullstack Testing Guide

## Quick Start (5 minutes)

### 1️⃣ Setup Test Users
```bash
# From project root
python setup_test_users.py
```

You'll see:
```
✅ Test users created in data/users.json

📝 Test Credentials:
==================================================
ADMIN USER:
  Email: admin@test.local
  Password: admin123

REGULAR USER:
  Email: user@test.local
  Password: user123
==================================================
```

### 2️⃣ Start Backend Server
```bash
python -m uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 3️⃣ Open Login Page in Browser
```
file:///c:/Users/ibrah/Desktop/Demolive/ui/login.html
```

### 4️⃣ Test Full Login Flow

**Step 1: Login Page**
- Backend URL: `http://localhost:8000`
- Email: `admin@test.local`
- Password: `admin123`
- Click **Login** → Should redirect to chatbot page

**Step 2: Chatbot Dashboard**
- Auto-loads your token from localStorage
- Click **Load** → Lists your conversations
- Type a message → Sends to backend chatbot
- Click **Logout** → Clears token, returns to login

---

## What's Happening Under The Hood

```
┌─────────────────┐
│  login.html     │
│ (email/password)│
└────────┬────────┘
         │
         │ POST /auth/login
         ↓
┌──────────────────────────┐
│   Backend (FastAPI)      │
│  1. Verify credentials   │
│  2. Hash/Compare passwd  │
│  3. Create JWT token     │
│  4. Return token         │
└────────┬─────────────────┘
         │
         │ Token → localStorage
         ↓
┌──────────────────────┐
│   chatbot.html       │
│ (Protected routes)   │
│ All API calls use AT │
└──────────────────────┘
```

---

## Test Scenarios

### ✅ Scenario 1: Valid Login
1. Email: `admin@test.local`
2. Password: `admin123`
3. Expected: ✅ Redirect to chatbot.html with token

### ❌ Scenario 2: Wrong Password
1. Email: `admin@test.local`
2. Password: `wrongpassword`
3. Expected: ❌ "Invalid credentials" error

### ❌ Scenario 3: Non-existent Email
1. Email: `nobody@test.local`
2. Password: `anything`
3. Expected: ❌ "Invalid Credentials" error

### ✅ Scenario 4: Session Persistence
1. Login successfully
2. Refresh page
3. Expected: ✅ Token still loaded (from localStorage)

### ✅ Scenario 5: Logout
1. Login as `user@test.local` / `user123`
2. Click **Logout** button
3. Expected: Token cleared, redirected to login

---

## Debugging Tips

**Network Errors?**
- Check CORS: ✅ Backend has `allow_origins=["*"]` in main.py
- Check backend URL format: Must be `http://localhost:8000` (not `localhost:8000`)

**Login fails silently?**
- Open Browser DevTools (F12) → Console
- Look for error messages
- Check backend logs for 401/403

**Token not loading in chatbot?**
- Open DevTools → Application → Local Storage
- Check `authToken` and `baseUrl` keys exist
- Manual fix: Open console debugger and set:
  ```javascript
  localStorage.setItem("authToken", "your-token-here");
  localStorage.setItem("baseUrl", "http://localhost:8000");
  ```

**ChatBot endpoint errors?**
- Ensure `/auth/login` works first (test in PostMan)
- Check chatbot routes are properly wired in main.py
- Backend logs show which endpoint is 404/403

---

## File Structure for Reference

```
Demolive/
├── ui/
│   ├── login.html          ← Login page
│   ├── chatbot.html        ← Protected chatbot (needs token)
│   └── chatbot_dashboard.py
├── app/
│   ├── main.py             ← FastAPI app + routers
│   └── api/routes/
│       ├── auth.py         ← /auth/login endpoint
│       └── chatbot.py      ← /chatbot/* endpoints
├── utils/
│   ├── auth.py             ← JWT token logic
│   └── user_store.py       ← User lookup
├── data/
│   └── users.json          ← Test users (populated by setup_test_users.py)
└── setup_test_users.py     ← ⭐ Run this first!
```

---

## Check Backend is Working

Open this URL in browser (no login needed):
```
http://localhost:8000/health
```

Should return:
```json
{"status": "healthy", "service": "diwan-backend"}
```

Also check Swagger docs:
```
http://localhost:8000/docs
```
