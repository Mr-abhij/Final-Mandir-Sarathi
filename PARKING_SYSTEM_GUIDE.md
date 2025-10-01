# 🚗 Smart Parking System for Mandir Sarathi

## Overview

The Smart Parking System is a comprehensive IoT-enabled parking management solution integrated with the Mandir Sarathi temple management platform. It provides real-time parking availability, automated entry/exit, navigation assistance, and emergency alert systems.

## 🌟 Key Features

### 1. **Real-Time Parking Availability**
- Live slot availability across all parking zones
- Visual occupancy indicators with color-coded status
- Zone-wise capacity monitoring
- Automatic updates every 30 seconds

### 2. **QR/Token-Based Entry**
- Integrated with darshan booking system
- Automatic parking reservation with temple visit
- QR code generation for contactless entry
- Barrier automation at parking gates

### 3. **Automatic Number Plate Recognition (ANPR)**
- Camera-based vehicle detection
- Automatic barrier opening for pre-booked vehicles
- Fraud prevention through plate verification
- Entry/exit logging with timestamps

### 4. **Navigation to Slot**
- Interactive parking map with zone visualization
- Turn-by-turn navigation to assigned slot
- Floor-wise slot allocation
- Google Maps integration for external navigation

### 5. **Dynamic Alerts & Updates**
- Real-time parking full notifications
- Alternative parking suggestions
- Temple authority dashboard for monitoring
- SMS/Email notifications for booking confirmations

### 6. **Payment Integration**
- Pre-payment during booking
- Digital payment at entry/exit
- Fee calculation based on vehicle type and zone
- Revenue tracking and analytics

### 7. **VIP/Emergency Parking Zones**
- Dedicated VIP parking with premium access
- Specially-abled parking with priority slots
- Emergency vehicle zones
- SOS alert system for parking emergencies

---

## 📋 System Architecture

### Backend Components

#### **Database Models** (`backend/models.py`)

1. **ParkingZone**
   - Zone management (General, VIP, Disabled, Emergency)
   - Capacity tracking
   - Location coordinates

2. **ParkingSlot**
   - Individual slot management
   - Status tracking (Available, Occupied, Reserved, Maintenance)
   - Vehicle type compatibility

3. **ParkingBooking**
   - Reservation management
   - QR code generation
   - Payment tracking
   - User linkage

4. **VehicleEntry**
   - ANPR entry logs
   - Entry/exit timestamps
   - Authorization tracking

5. **ParkingAlert**
   - SOS emergency alerts
   - Maintenance notifications
   - Security incidents

#### **API Routes**

**User Routes** (`backend/routes/parking_routes.py`)
- `GET /api/parking/availability` - Get real-time availability
- `GET /api/parking/zones` - List all parking zones
- `POST /api/parking/book` - Book a parking slot
- `POST /api/parking/entry/anpr` - ANPR-based entry
- `GET /api/parking/entry/<qr_code>` - QR-based entry
- `POST /api/parking/exit` - Process vehicle exit
- `GET /api/parking/my-bookings` - Get user's bookings
- `POST /api/parking/alert` - Create SOS/alert
- `GET /api/parking/alerts` - Get active alerts

**Admin Routes** (`backend/routes/parking_admin_routes.py`)
- `GET /api/admin/parking/dashboard` - Admin dashboard data
- `GET/POST /api/admin/parking/zones` - Manage zones
- `GET/POST /api/admin/parking/slots` - Manage slots
- `GET /api/admin/parking/bookings` - View all bookings
- `POST /api/admin/parking/bookings/<id>/cancel` - Cancel booking
- `GET /api/admin/parking/analytics` - Analytics & reports
- `GET /api/admin/parking/entry-logs` - Vehicle entry logs
- `POST /api/admin/parking/alerts/<id>/resolve` - Resolve alerts

### Frontend Components

#### **User Components** (`src/components/parking/`)

1. **ParkingBooking.tsx**
   - Parking slot reservation
   - Vehicle details input
   - Zone selection
   - QR code display

2. **ParkingMap.tsx**
   - Live parking map
   - Zone visualization
   - Occupancy indicators
   - Navigation integration

3. **ParkingSOSAlert.tsx**
   - Emergency SOS button
   - Alert reporting
   - Issue description
   - Quick emergency actions

#### **Admin Components**

4. **ParkingAdminDashboard.tsx**
   - Real-time monitoring
   - Zone statistics
   - Revenue tracking
   - Entry logs
   - Alert management

---

## 🚀 Setup & Installation

### 1. Database Migration

Run the parking system migration to create tables and sample data:

```bash
cd backend
python migrations/add_parking_system.py
```

This will create:
- 6 parking zones (General, VIP, Disabled, Emergency, Two-Wheeler, Four-Wheeler)
- 275 parking slots across all zones
- Sample data for testing

### 2. Backend Setup

Ensure Flask server is running:

```bash
cd backend
python app.py
```

The parking routes will be automatically registered at:
- User APIs: `http://localhost:5000/api/parking/*`
- Admin APIs: `http://localhost:5000/api/admin/parking/*`

### 3. Frontend Integration

The parking components are ready to use. Import them in your routes:

```tsx
import ParkingBooking from '@/components/parking/ParkingBooking';
import ParkingMap from '@/components/parking/ParkingMap';
import ParkingSOSAlert from '@/components/parking/ParkingSOSAlert';
import ParkingAdminDashboard from '@/components/parking/ParkingAdminDashboard';
```

---

## 💡 Usage Guide

### For Devotees

#### **Booking Parking**

1. **Standalone Booking:**
   ```tsx
   <ParkingBooking />
   ```
   - Enter phone number
   - Enter vehicle number
   - Select vehicle type (2-wheeler/4-wheeler)
   - Choose booking date
   - Submit to get QR code

2. **Integrated with Darshan Booking:**
   - Add parking during darshan token booking
   - Automatic zone assignment based on darshan type
   - Combined QR code for both services

#### **Entry Process**

**Option 1: QR Code Entry**
1. Show QR code at parking gate
2. System scans and validates
3. Barrier opens automatically
4. Navigate to assigned slot using map

**Option 2: ANPR Entry**
1. Drive to parking gate
2. Camera captures vehicle number
3. System validates booking
4. Barrier opens if authorized
5. Slot details displayed on screen

#### **Navigation**
```tsx
<ParkingMap />
```
- View real-time availability
- See assigned slot location
- Get turn-by-turn directions
- Check zone occupancy

#### **Emergency SOS**
```tsx
<ParkingSOSAlert />
```
- Quick SOS buttons for emergencies
- Report security issues
- Request medical help
- Maintenance alerts

### For Temple Authorities

#### **Dashboard Monitoring**
```tsx
<ParkingAdminDashboard />
```

**Overview Tab:**
- Total capacity and availability
- Today's bookings and revenue
- Active alerts
- Real-time occupancy

**Zone Status Tab:**
- Zone-wise statistics
- Occupancy rates
- Available slots

**Recent Entries Tab:**
- Vehicle entry logs
- ANPR vs QR entries
- Unauthorized attempts

**Analytics Tab:**
- Daily booking trends
- Revenue analysis
- Peak hour identification
- Vehicle type distribution

#### **Zone Management**

**Create New Zone:**
```javascript
await api.createParkingZone({
  name: "North Parking",
  zone_type: "general",
  total_slots: 50,
  location_description: "Near North Gate",
  map_coordinates: "19.0760,72.8777"
});
```

**Update Zone:**
```javascript
await api.updateParkingZone(zoneId, {
  available_slots: 45,
  is_active: true
});
```

#### **Slot Management**

**Create Slots:**
```javascript
await api.createParkingSlot({
  slot_number: "GA-001",
  zone_id: 1,
  vehicle_type: "any",
  floor_level: 0,
  is_covered: true
});
```

**Update Slot Status:**
```javascript
await api.updateParkingSlot(slotId, {
  status: "maintenance"
});
```

---

## 🔧 Configuration

### Parking Fees

Fees are calculated in `parking_routes.py`:

```python
def calculate_parking_fee(vehicle_type, zone_type, is_vip=False):
    base_fee = {
        'two_wheeler': 20,
        'four_wheeler': 50
    }
    
    zone_multiplier = {
        'general': 1.0,
        'vip': 3.0,
        'disabled': 0.5,  # 50% discount
        'emergency': 0.0   # Free
    }
    
    return base_fee[vehicle_type] * zone_multiplier[zone_type]
```

### Zone Types

Available zone types:
- `general` - Standard parking
- `vip` - Premium parking (3x fee)
- `disabled` - Specially-abled (50% discount)
- `emergency` - Emergency vehicles (free)
- `two_wheeler` - Two-wheeler only
- `four_wheeler` - Four-wheeler only

### Alert Types

Supported alert types:
- `sos` - General emergency
- `medical` - Medical emergency
- `fire` - Fire emergency
- `security` - Security issue
- `maintenance` - Maintenance required
- `full` - Parking full notification

---

## 📊 API Examples

### Get Parking Availability

```javascript
const availability = await api.getParkingAvailability('four_wheeler', 'general');
console.log(availability);
// {
//   success: true,
//   zones: [...],
//   total_slots: 275,
//   total_available: 180,
//   occupancy_rate: 34.5
// }
```

### Book Parking

```javascript
const booking = await api.bookParking({
  phone: '+919876543210',
  vehicle_number: 'MH 01 AB 1234',
  vehicle_type: 'four_wheeler',
  booking_date: '2025-10-01T00:00:00Z',
  zone_type: 'general'
});
console.log(booking);
// {
//   success: true,
//   booking: {...},
//   qr_code: 'data:image/png;base64,...',
//   slot_info: {
//     slot_number: 'GA-015',
//     zone_name: 'Main Parking - Zone A',
//     floor_level: 0,
//     location: 'Near Main Temple Entrance'
//   }
// }
```

### ANPR Entry

```javascript
const entry = await api.anprEntry({
  vehicle_number: 'MH01AB1234',
  entry_gate: 'Main Gate',
  confidence_score: 0.95,
  image_path: '/captures/img_001.jpg'
});
console.log(entry);
// {
//   success: true,
//   authorized: true,
//   booking: {...},
//   slot_info: {
//     slot_number: 'GA-015',
//     directions: 'Proceed to Main Parking - Zone A'
//   }
// }
```

### Create SOS Alert

```javascript
const alert = await api.createParkingAlert({
  alert_type: 'medical',
  description: 'Person collapsed in parking area',
  reported_by: '+919876543210',
  severity: 'critical'
});
console.log(alert);
// {
//   success: true,
//   message: 'Alert created successfully. Authorities have been notified.',
//   alert: {...}
// }
```

---

## 🔐 Security Features

1. **User Authentication**
   - Phone number verification
   - QR code encryption
   - Booking validation

2. **ANPR Security**
   - Plate number verification
   - Confidence score threshold
   - Unauthorized entry logging

3. **Admin Protection**
   - Session-based authentication
   - Role-based access control
   - Audit logging

4. **Data Privacy**
   - Encrypted vehicle information
   - Secure payment processing
   - GDPR compliance ready

---

## 📈 Analytics & Reporting

### Available Reports

1. **Daily Bookings Trend**
   - Bookings per day
   - Peak booking times
   - Cancellation rates

2. **Revenue Analysis**
   - Daily/weekly/monthly revenue
   - Zone-wise revenue
   - Payment method distribution

3. **Vehicle Distribution**
   - Two-wheeler vs four-wheeler
   - Zone preferences
   - VIP usage statistics

4. **Peak Hours Analysis**
   - Entry time distribution
   - Exit time patterns
   - Duration analysis

5. **Zone Popularity**
   - Most used zones
   - Occupancy patterns
   - Utilization rates

---

## 🚨 Emergency Procedures

### SOS Alert Flow

1. **User triggers SOS**
   - Quick action button or detailed form
   - Location automatically captured
   - Alert severity assigned

2. **System Response**
   - Immediate notification to authorities
   - Alert logged in database
   - Status tracking initiated

3. **Authority Action**
   - View alert on dashboard
   - Dispatch emergency services
   - Update alert status
   - Mark as resolved

### Alert Severity Levels

- **Low** - Minor issues, routine maintenance
- **Medium** - Non-urgent security concerns
- **High** - Urgent attention required
- **Critical** - Life-threatening emergencies

---

## 🔄 Integration Points

### With Darshan Booking System

```python
# In token_routes.py
if data.get('with_parking', False):
    # Automatic parking booking
    # Zone assignment based on darshan type
    # Combined QR code generation
```

### With Payment Gateway

```python
# Payment integration
parking_fee = calculate_parking_fee(vehicle_type, zone_type)
payment_status = process_payment(parking_fee)
```

### With SMS/Email Notifications

```python
# Send booking confirmation
send_sms(phone, f"Parking booked: Slot {slot_number}")
send_email(email, booking_details, qr_code)
```

---

## 🛠️ Troubleshooting

### Common Issues

**1. QR Code Not Scanning**
- Ensure good lighting
- Clean camera lens
- Regenerate QR if corrupted

**2. ANPR Not Detecting**
- Check camera alignment
- Verify plate visibility
- Manual entry fallback available

**3. Booking Fails**
- Verify parking availability
- Check user registration
- Validate vehicle number format

**4. Payment Issues**
- Retry payment
- Contact support
- Manual payment option

---

## 📞 Support

### Emergency Contacts
- **Parking Helpline:** +91-XXXX-XXXXXX
- **Temple Security:** +91-XXXX-XXXXXX
- **Technical Support:** support@mandirsarathi.com

### Admin Support
- **Dashboard Issues:** admin@mandirsarathi.com
- **System Errors:** tech@mandirsarathi.com

---

## 🎯 Future Enhancements

1. **AI-Powered Features**
   - Predictive parking availability
   - Smart slot recommendations
   - Traffic flow optimization

2. **Advanced ANPR**
   - Multi-camera support
   - License plate recognition for all states
   - Vehicle type auto-detection

3. **Mobile App**
   - Dedicated parking app
   - Push notifications
   - Offline QR code access

4. **IoT Integration**
   - Sensor-based slot detection
   - Automated barrier systems
   - Environmental monitoring

5. **Enhanced Analytics**
   - Machine learning predictions
   - Custom report generation
   - Export to Excel/PDF

---

## 📝 License & Credits

**Developed for:** Mandir Sarathi Temple Management System  
**Version:** 2.0.0  
**Last Updated:** October 2025

---

## ✅ Quick Start Checklist

- [ ] Run database migration
- [ ] Start Flask backend
- [ ] Configure parking zones
- [ ] Create parking slots
- [ ] Test QR code generation
- [ ] Verify ANPR integration
- [ ] Set up payment gateway
- [ ] Configure SMS/Email
- [ ] Train staff on admin dashboard
- [ ] Test emergency SOS system

---

**For detailed API documentation, refer to the API endpoints section in the main README.**
