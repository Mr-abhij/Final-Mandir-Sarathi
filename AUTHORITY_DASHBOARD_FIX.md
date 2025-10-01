# 🔧 Authority Dashboard Not Loading - Quick Fix

## Issue
The authority dashboard requires authentication and may not be loading properly.

## Quick Solutions

### Solution 1: Login First (Recommended)

1. **Go to Authority Login:**
   - Visit: `http://localhost:8082/authority`
   
2. **Use Default Credentials:**
   ```
   Username: admin
   Password: temple123
   ```

3. **After Login:**
   - You'll be redirected to `/authority/dashboard`
   - Dashboard should load with all features

### Solution 2: Bypass Authentication (Development Only)

If you need to test without login, temporarily modify the auth check:

**File:** `src/pages/AuthorityDashboardPage.tsx`

Change line 13-21 from:
```typescript
const token = localStorage.getItem('authority-token');

if (!token) {
  navigate('/authority');
} else {
  setIsAuthenticated(true);
}
```

To:
```typescript
// TEMPORARY: Auto-authenticate for development
setIsAuthenticated(true);
localStorage.setItem('authority-token', 'dev-token');
```

**⚠️ Remember to revert this after testing!**

### Solution 3: Check Backend Connection

1. **Verify Backend is Running:**
   ```bash
   cd backend
   python app.py
   ```

2. **Test API Endpoint:**
   Open browser and visit:
   ```
   http://localhost:5000/
   ```
   
   You should see:
   ```json
   {
     "name": "Smart Pilgrim Queue Management System",
     "version": "2.0.0",
     "status": "running"
   }
   ```

3. **Test Login API:**
   ```bash
   curl -X POST http://localhost:5000/api/admin/login \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","password":"temple123"}'
   ```

### Solution 4: Check Console Errors

1. **Open Browser DevTools:**
   - Press `F12` or `Ctrl+Shift+I`
   - Go to "Console" tab

2. **Look for errors like:**
   - `Failed to fetch` - Backend not running
   - `401 Unauthorized` - Login required
   - `404 Not Found` - Wrong API endpoint
   - `CORS error` - Backend CORS issue

3. **Check Network Tab:**
   - See which API calls are failing
   - Check response status codes

## Common Issues & Fixes

### Issue 1: "Verifying authentication..." stuck

**Cause:** Frontend can't reach backend

**Fix:**
```bash
# Terminal 1 - Start Backend
cd backend
python app.py

# Terminal 2 - Start Frontend  
npm run dev
```

### Issue 2: "Access Denied" message

**Cause:** No auth token in localStorage

**Fix:** Login at `/authority` first

### Issue 3: Dashboard loads but no data

**Cause:** API endpoints not working

**Fix:**
1. Check backend console for errors
2. Verify database is initialized:
   ```bash
   cd backend
   python -c "from app import create_app; from models import db; app = create_app(); app.app_context().push(); db.create_all(); print('DB ready')"
   ```

### Issue 4: Parking Admin Dashboard not loading

**Cause:** Parking routes not registered or database not initialized

**Fix:**
1. **Initialize Parking Database:**
   ```bash
   cd backend
   python setup_parking.py
   ```

2. **Verify Routes:**
   Check `http://localhost:5000/` for parking endpoints

## Testing the Dashboard

### Step-by-Step Test:

1. **Start Backend:**
   ```bash
   cd backend
   python app.py
   ```
   
   Wait for:
   ```
   🛕 Smart Pilgrim Queue Management System
   =========================================
   Backend server starting...
   URL: http://localhost:5000
   ```

2. **Start Frontend:**
   ```bash
   npm run dev
   ```
   
   Wait for:
   ```
   ➜  Local:   http://localhost:8082/
   ```

3. **Login:**
   - Go to: `http://localhost:8082/authority`
   - Username: `admin`
   - Password: `temple123`
   - Click "Login"

4. **Access Dashboards:**
   - Main Dashboard: `http://localhost:8082/authority/dashboard`
   - Parking Dashboard: `http://localhost:8082/parking/admin`

## Parking Admin Dashboard Specific

The parking admin dashboard (`/parking/admin`) requires:

1. **Backend Running:** Flask server on port 5000
2. **Database Initialized:** Parking tables created
3. **Admin Logged In:** Valid auth token

### Quick Test:

```bash
# 1. Initialize parking database
cd backend
python setup_parking.py

# 2. Test parking API
curl http://localhost:5000/api/parking/availability

# Should return parking zones data
```

## Debug Commands

### Check if Backend is Running:
```bash
curl http://localhost:5000/health
```

### Check Parking API:
```bash
curl http://localhost:5000/api/parking/zones
```

### Check Admin API (requires auth):
```bash
curl http://localhost:5000/api/admin/parking/dashboard \
  -H "Cookie: session=your-session-cookie"
```

## Still Not Working?

### Check These Files:

1. **Backend App:** `backend/app.py`
   - Are parking routes registered?
   - Line 45-52 should have parking blueprints

2. **Frontend Routes:** `src/App.tsx`
   - Line 112-115 should have parking routes

3. **Navigation:** `src/components/layout/Navigation.tsx`
   - Line 24-26 should have parking links (pilgrim)
   - Line 36 should have parking link (authority)

### Get Detailed Logs:

**Backend:**
```bash
cd backend
python app.py 2>&1 | tee backend.log
```

**Frontend:**
```bash
npm run dev 2>&1 | tee frontend.log
```

Check the log files for errors.

## Quick Fix Script

Create a file `test_dashboard.py` in backend:

```python
from app import create_app
from models import db, Admin

app = create_app()

with app.app_context():
    # Create tables
    db.create_all()
    
    # Check if admin exists
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        admin = Admin(username='admin')
        admin.set_password('temple123')
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created")
    else:
        print("✅ Admin user exists")
    
    print("\nLogin with:")
    print("Username: admin")
    print("Password: temple123")
```

Run it:
```bash
cd backend
python test_dashboard.py
```

## Summary

**Most Common Fix:**
1. Make sure backend is running: `python app.py`
2. Make sure frontend is running: `npm run dev`
3. Login at `/authority` with `admin` / `temple123`
4. Navigate to dashboard

**For Parking Dashboard:**
1. Run `python setup_parking.py` once
2. Login as admin
3. Go to `/parking/admin`

Need more help? Check the browser console (F12) for specific error messages!
