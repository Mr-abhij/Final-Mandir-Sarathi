# Darshan Booking Enhancement - Update Documentation

## Overview
Enhanced the booking system to include **darshan type categories** with different fees and **preferred date selection**.

## New Features Added

### 1. **Darshan Type Categories**
Users can now select from three darshan types:

| Type | Fee | Description |
|------|-----|-------------|
| **General Darshan** | ₹50 | Standard darshan experience |
| **VIP Darshan** | ₹500 | Priority access with shorter wait time |
| **Special Darshan** | ₹1000 | Premium experience with exclusive access |

### 2. **Preferred Date Selection**
- Users can select their preferred date for darshan
- Date picker with minimum date set to today
- Prevents booking for past dates

### 3. **Dynamic Fee Calculation**
- Total fee automatically calculated based on:
  - Selected darshan type
  - Number of members
- Real-time fee display in booking form

## Changes Made

### Backend Changes

#### 1. **Database Model** (`backend/models.py`)
Added three new fields to the `Token` model:
```python
darshan_type = db.Column(db.Enum('general', 'vip', 'special'), default='general', nullable=False)
fee = db.Column(db.Float, default=0.0, nullable=False)
preferred_date = db.Column(db.Date, nullable=False)
```

#### 2. **API Routes** (`backend/routes/token_routes.py`)
- Updated `/book-token` endpoint to accept new fields:
  - `darshanType` (required)
  - `preferredDate` (required)
- Added fee calculation logic based on darshan type
- Updated validation to check for new required fields

#### 3. **Email Service** (`backend/utils/email_service.py`)
Enhanced booking confirmation emails to include:
- Darshan type
- Fee amount
- Preferred date

### Frontend Changes

#### 1. **BookingForm Component** (`src/components/pilgrim/BookingForm.tsx`)
Added new form fields:
- **Darshan Type Selector**: Dropdown with three options showing fees
- **Preferred Date Picker**: Date input with validation
- **Total Fee Display**: Shows calculated total fee prominently

#### 2. **VoiceBookingForm Component** (`src/components/pilgrim/VoiceBookingForm.tsx`)
- Added voice recognition support for darshan type selection
- Integrated date picker for preferred date
- Added total fee display

### Database Migration

#### Migration Script (`backend/migrations/add_darshan_fields.py`)
Run this script to update existing database:
```bash
cd backend
python migrations/add_darshan_fields.py
```

The script will:
- Add `darshan_type` column (default: 'general')
- Add `fee` column (default: 50.0)
- Add `preferred_date` column
- Update existing records with appropriate defaults

## How to Use

### For Users

1. **Select Darshan Type**:
   - Choose from General, VIP, or Special darshan
   - See the fee and description for each type

2. **Choose Preferred Date**:
   - Select your desired date from the date picker
   - Only future dates are available

3. **View Total Fee**:
   - Total fee is automatically calculated
   - Displayed prominently before booking

4. **Complete Booking**:
   - Fill in all required fields
   - Submit to receive QR code and confirmation

### For Developers

#### Running the Migration
```bash
cd backend
python migrations/add_darshan_fields.py
```

#### Testing the Changes
1. Start the backend server:
   ```bash
   cd backend
   python app.py
   ```

2. Start the frontend:
   ```bash
   npm run dev
   ```

3. Test booking with different darshan types and dates

## API Changes

### Updated Request Format
```json
{
  "name": "John Doe",
  "phone": "+919876543210",
  "email": "john@example.com",
  "idProof": "AADHAAR123456",
  "slotTime": "2025-10-01T09:00:00Z",
  "memberCount": 2,
  "darshanType": "vip",
  "preferredDate": "2025-10-01T00:00:00Z"
}
```

### Updated Response Format
```json
{
  "success": true,
  "token_id": "PILGRIM_ABC123_001",
  "qr_url": "/static/qrs/PILGRIM_ABC123_001.png",
  "qr_base64": "data:image/png;base64,...",
  "email_sent": true,
  "message": "Token booked successfully! Email confirmation sent to your email."
}
```

## Fee Structure

The fee structure is defined in the frontend and backend:

**Frontend** (`DARSHAN_TYPES` constant):
```typescript
const DARSHAN_TYPES = [
  { value: 'general', label: 'General Darshan', fee: 50 },
  { value: 'vip', label: 'VIP Darshan', fee: 500 },
  { value: 'special', label: 'Special Darshan', fee: 1000 }
];
```

**Backend** (`fee_structure` in token_routes.py):
```python
fee_structure = {
    'general': 50.0,
    'vip': 500.0,
    'special': 1000.0
}
```

## Email Notification Updates

Booking confirmation emails now include:
- **Darshan Type**: Displayed prominently
- **Fee**: Shows the fee amount in ₹
- **Preferred Date**: Shows the selected date
- **Total Amount**: Calculated based on members × fee

## Validation Rules

1. **Darshan Type**: Must be one of 'general', 'vip', or 'special'
2. **Preferred Date**: Must be today or a future date
3. **Fee**: Automatically calculated, cannot be manually set
4. **All existing validations** remain in place

## Backward Compatibility

- Existing tokens without these fields will have defaults:
  - `darshan_type`: 'general'
  - `fee`: 50.0
  - `preferred_date`: Derived from slot_time

## Notes

- Fee amounts can be easily adjusted by modifying the `DARSHAN_TYPES` constant and `fee_structure` dictionary
- The system prevents booking for past dates
- Total fee is calculated dynamically: `fee × memberCount`
- All changes are reflected in email confirmations

## Support

For any issues or questions, please contact the development team.
