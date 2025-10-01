# 🚀 How to Start the Mandir Sarathi App with Smart Parking System

## ✅ Prerequisites Complete
- Database tables created ✓
- Parking system integrated ✓
- All routes configured ✓

## 📝 Start Instructions

### Step 1: Start Backend Server

Open a **new terminal** and run:

```bash
cd backend
python app.py
```

You should see:
```
🛕 Smart Pilgrim Queue Management System
=========================================
Backend server starting...
URL: http://localhost:5000
Mode: Development
```

**Keep this terminal running!**

### Step 2: Start Frontend Server

Open **another new terminal** and run:

```bash
npm run dev
```

You should see:
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:8082/
```

**Keep this terminal running too!**

### Step 3: Access the App

Open your browser and go to:
- **Main App:** http://localhost:8082/
- **Parking Booking:** http://localhost:8082/parking/book
- **Parking Map:** http://localhost:8082/parking/map
- **Parking SOS:** http://localhost:8082/parking/sos
- **Admin Dashboard:** http://localhost:8082/parking/admin

## 🗄️ Initialize Parking Data (Optional)

If you want sample parking zones and slots, run this **once**:

```bash
cd backend
python setup_parking.py
```

This creates:
- 6 parking zones (General, VIP, Disabled, Emergency, Two-Wheeler, Four-Wheeler)
- 275 parking slots
- Test user (Phone: +919876543210)

## 🎯 Smart Parking System Features

### For Devotees:
1. **Book Parking** (`/parking/book`)
   - Reserve parking slot
   - Get QR code
   - Choose vehicle type

2. **View Parking Map** (`/parking/map`)
   - Real-time availability
   - Zone occupancy
   - Navigation to slot

3. **Emergency SOS** (`/parking/sos`)
   - Quick emergency buttons
   - Report issues
   - Alert authorities

### For Admins:
4. **Admin Dashboard** (`/parking/admin`)
   - Real-time monitoring
   - Zone statistics
   - Revenue tracking
   - Entry logs
   - Alert management

## 🔗 API Endpoints

### User APIs (http://localhost:5000/api/parking/)
- `GET /availability` - Real-time parking availability
- `POST /book` - Book parking slot
- `POST /entry/anpr` - ANPR-based entry
- `GET /entry/<qr_code>` - QR code entry
- `POST /exit` - Process vehicle exit
- `GET /my-bookings` - User's bookings
- `POST /alert` - Create SOS/alert

### Admin APIs (http://localhost:5000/api/admin/parking/)
- `GET /dashboard` - Dashboard data
- `GET /zones` - Manage zones
- `GET /bookings` - View all bookings
- `GET /analytics` - Analytics & reports
- `GET /entry-logs` - Vehicle entry logs

## 🛠️ Troubleshooting

### Backend won't start?
- Check if Python is installed: `python --version`
- Install requirements: `pip install -r requirements.txt`
- Check if port 5000 is free

### Frontend won't start?
- Check if Node.js is installed: `node --version`
- Install dependencies: `npm install`
- Check if port 8082 is free

### Database errors?
- Run: `python -c "from app import create_app; from models import db; app = create_app(); app.app_context().push(); db.create_all()"`
- This will create all necessary tables

## 📚 Documentation

- **Complete Guide:** `PARKING_SYSTEM_GUIDE.md`
- **Backend Models:** `backend/models.py`
- **API Routes:** `backend/routes/parking_routes.py`
- **Frontend Components:** `src/components/parking/`

## ✨ You're Ready!

Both servers should now be running. Visit http://localhost:8082/ to see your app with the new Smart Parking System!

---

**Need Help?**
- Check `PARKING_SYSTEM_GUIDE.md` for detailed documentation
- All parking routes are under `/parking/*`
- Admin features require login (use existing admin credentials)
