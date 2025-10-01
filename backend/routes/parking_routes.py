"""
Parking Routes for Smart Parking System
Handles parking booking, availability, ANPR entry, and real-time status
"""
from flask import Blueprint, request, jsonify, session
from models import db, ParkingZone, ParkingSlot, ParkingBooking, VehicleEntry, ParkingAlert, User, Token
from datetime import datetime, date, timedelta
from sqlalchemy import and_, or_, func
import random

parking_bp = Blueprint('parking', __name__)

# ==================== PARKING AVAILABILITY ====================

@parking_bp.route('/parking/availability', methods=['GET'])
def get_parking_availability():
    """Get real-time parking availability across all zones"""
    try:
        # Get query parameters
        zone_type = request.args.get('zone_type')
        vehicle_type = request.args.get('vehicle_type')
        
        # Build query
        query = ParkingZone.query.filter_by(is_active=True)
        
        if zone_type:
            query = query.filter_by(zone_type=zone_type)
        
        zones = query.all()
        
        availability_data = []
        for zone in zones:
            # Get available slots for specific vehicle type if specified
            if vehicle_type:
                available_slots = ParkingSlot.query.filter(
                    and_(
                        ParkingSlot.zone_id == zone.id,
                        ParkingSlot.status == 'available',
                        or_(
                            ParkingSlot.vehicle_type == vehicle_type,
                            ParkingSlot.vehicle_type == 'any'
                        )
                    )
                ).count()
            else:
                available_slots = ParkingSlot.query.filter_by(
                    zone_id=zone.id,
                    status='available'
                ).count()
            
            zone_data = zone.to_dict()
            zone_data['available_slots'] = available_slots
            availability_data.append(zone_data)
        
        # Calculate total availability
        total_slots = sum(z['total_slots'] for z in availability_data)
        total_available = sum(z['available_slots'] for z in availability_data)
        
        return jsonify({
            'success': True,
            'zones': availability_data,
            'total_slots': total_slots,
            'total_available': total_available,
            'occupancy_rate': round((total_slots - total_available) / total_slots * 100, 2) if total_slots > 0 else 0
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch parking availability',
            'error': str(e)
        }), 500

@parking_bp.route('/parking/zones', methods=['GET'])
def get_parking_zones():
    """Get all parking zones with details"""
    try:
        zones = ParkingZone.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'zones': [zone.to_dict() for zone in zones]
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch parking zones',
            'error': str(e)
        }), 500

# ==================== PARKING BOOKING ====================

@parking_bp.route('/parking/book', methods=['POST'])
def book_parking():
    """Book a parking slot"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['phone', 'vehicle_number', 'vehicle_type', 'booking_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Missing required field: {field}'
                }), 400
        
        # Find or create user
        user = User.query.filter_by(phone=data['phone']).first()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found. Please register first.'
            }), 404
        
        # Parse booking date
        booking_date = datetime.fromisoformat(data['booking_date'].replace('Z', '+00:00')).date()
        
        # Check if user already has parking for this date
        existing_booking = ParkingBooking.query.filter(
            and_(
                ParkingBooking.user_id == user.id,
                ParkingBooking.booking_date == booking_date,
                ParkingBooking.status.in_(['reserved', 'active'])
            )
        ).first()
        
        if existing_booking:
            return jsonify({
                'success': False,
                'message': 'You already have a parking booking for this date',
                'booking': existing_booking.to_dict()
            }), 400
        
        # Determine zone preference
        zone_type = data.get('zone_type', 'general')
        is_vip = data.get('is_vip', False)
        is_emergency = data.get('is_emergency', False)
        
        # Override zone type for VIP/Emergency
        if is_vip:
            zone_type = 'vip'
        elif is_emergency:
            zone_type = 'emergency'
        elif data.get('specially_abled', False):
            zone_type = 'disabled'
        
        # Find available slot
        available_slot = find_available_slot(
            vehicle_type=data['vehicle_type'],
            zone_type=zone_type,
            booking_date=booking_date
        )
        
        if not available_slot:
            # Try to find alternative zones
            alternative_zones = get_alternative_zones(zone_type)
            return jsonify({
                'success': False,
                'message': f'No parking available in {zone_type} zone',
                'alternative_zones': alternative_zones
            }), 404
        
        # Calculate parking fee
        parking_fee = calculate_parking_fee(
            vehicle_type=data['vehicle_type'],
            zone_type=zone_type,
            is_vip=is_vip
        )
        
        # Create parking booking
        booking = ParkingBooking(
            user_id=user.id,
            token_id=data.get('token_id'),
            slot_id=available_slot.id,
            vehicle_number=data['vehicle_number'].upper(),
            vehicle_type=data['vehicle_type'],
            booking_date=booking_date,
            status='reserved',
            parking_fee=parking_fee,
            payment_status='pending',
            is_vip=is_vip,
            is_emergency=is_emergency
        )
        
        # Generate QR code
        booking.qr_code = booking.generate_parking_qr()
        
        # Update slot status
        available_slot.status = 'reserved'
        
        # Update zone available slots
        zone = available_slot.zone
        zone.available_slots = max(0, zone.available_slots - 1)
        
        db.session.add(booking)
        db.session.commit()
        
        # Get QR code data
        qr_data = booking.get_parking_qr_data()
        
        return jsonify({
            'success': True,
            'message': 'Parking booked successfully',
            'booking': booking.to_dict(),
            'qr_code': qr_data['qr_base64'] if qr_data else None,
            'slot_info': {
                'slot_number': available_slot.slot_number,
                'zone_name': zone.name,
                'floor_level': available_slot.floor_level,
                'is_covered': available_slot.is_covered,
                'location': zone.location_description,
                'map_coordinates': zone.map_coordinates
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to book parking',
            'error': str(e)
        }), 500

# ==================== ANPR & QR ENTRY ====================

@parking_bp.route('/parking/entry/anpr', methods=['POST'])
def anpr_entry():
    """Handle ANPR-based vehicle entry"""
    try:
        data = request.get_json()
        
        vehicle_number = data.get('vehicle_number', '').upper()
        entry_gate = data.get('entry_gate', 'Main Gate')
        confidence_score = data.get('confidence_score', 0.0)
        image_path = data.get('image_path')
        
        if not vehicle_number:
            return jsonify({
                'success': False,
                'message': 'Vehicle number is required'
            }), 400
        
        # Check for existing booking
        today = date.today()
        booking = ParkingBooking.query.filter(
            and_(
                ParkingBooking.vehicle_number == vehicle_number,
                ParkingBooking.booking_date == today,
                ParkingBooking.status == 'reserved'
            )
        ).first()
        
        if booking:
            # Authorized entry - update booking
            booking.status = 'active'
            booking.entry_time = datetime.utcnow()
            
            # Update slot status
            if booking.slot:
                booking.slot.status = 'occupied'
            
            # Create entry log
            entry_log = VehicleEntry(
                vehicle_number=vehicle_number,
                booking_id=booking.id,
                entry_type='anpr',
                entry_gate=entry_gate,
                entry_time=datetime.utcnow(),
                image_path=image_path,
                confidence_score=confidence_score,
                is_authorized=True
            )
            
            db.session.add(entry_log)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Welcome! Barrier opening...',
                'authorized': True,
                'booking': booking.to_dict(),
                'slot_info': {
                    'slot_number': booking.slot.slot_number if booking.slot else None,
                    'zone_name': booking.slot.zone.name if booking.slot and booking.slot.zone else None,
                    'floor_level': booking.slot.floor_level if booking.slot else None,
                    'directions': f'Proceed to {booking.slot.zone.name if booking.slot and booking.slot.zone else "assigned zone"}'
                }
            }), 200
        else:
            # Unauthorized entry
            entry_log = VehicleEntry(
                vehicle_number=vehicle_number,
                entry_type='anpr',
                entry_gate=entry_gate,
                entry_time=datetime.utcnow(),
                image_path=image_path,
                confidence_score=confidence_score,
                is_authorized=False
            )
            
            db.session.add(entry_log)
            db.session.commit()
            
            return jsonify({
                'success': False,
                'message': 'No booking found for this vehicle',
                'authorized': False,
                'vehicle_number': vehicle_number,
                'suggestion': 'Please book parking through the app'
            }), 403
            
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'ANPR entry failed',
            'error': str(e)
        }), 500

@parking_bp.route('/parking/entry/<qr_code>', methods=['GET', 'POST'])
def qr_entry(qr_code):
    """Handle QR code-based parking entry"""
    try:
        # Find booking by QR code
        booking = ParkingBooking.query.filter_by(qr_code=qr_code).first()
        
        if not booking:
            return jsonify({
                'success': False,
                'message': 'Invalid parking QR code'
            }), 404
        
        # Check if already entered
        if booking.status == 'active':
            return jsonify({
                'success': True,
                'message': 'Already checked in',
                'booking': booking.to_dict(),
                'entry_time': booking.entry_time.isoformat() if booking.entry_time else None
            }), 200
        
        # Check if booking is for today
        if booking.booking_date != date.today():
            return jsonify({
                'success': False,
                'message': f'This booking is for {booking.booking_date.isoformat()}, not today'
            }), 400
        
        # Update booking status
        booking.status = 'active'
        booking.entry_time = datetime.utcnow()
        
        # Update slot status
        if booking.slot:
            booking.slot.status = 'occupied'
        
        # Create entry log
        entry_log = VehicleEntry(
            vehicle_number=booking.vehicle_number,
            booking_id=booking.id,
            entry_type='qr',
            entry_time=datetime.utcnow(),
            is_authorized=True
        )
        
        db.session.add(entry_log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Welcome! Proceed to {booking.slot.zone.name if booking.slot and booking.slot.zone else "parking area"}',
            'booking': booking.to_dict(),
            'slot_info': {
                'slot_number': booking.slot.slot_number if booking.slot else None,
                'zone_name': booking.slot.zone.name if booking.slot and booking.slot.zone else None,
                'floor_level': booking.slot.floor_level if booking.slot else None,
                'map_coordinates': booking.slot.zone.map_coordinates if booking.slot and booking.slot.zone else None
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'QR entry failed',
            'error': str(e)
        }), 500

# ==================== PARKING EXIT ====================

@parking_bp.route('/parking/exit', methods=['POST'])
def parking_exit():
    """Handle vehicle exit from parking"""
    try:
        data = request.get_json()
        
        vehicle_number = data.get('vehicle_number', '').upper()
        qr_code = data.get('qr_code')
        
        # Find active booking
        booking = None
        if qr_code:
            booking = ParkingBooking.query.filter_by(qr_code=qr_code, status='active').first()
        elif vehicle_number:
            booking = ParkingBooking.query.filter_by(
                vehicle_number=vehicle_number,
                status='active'
            ).order_by(ParkingBooking.entry_time.desc()).first()
        
        if not booking:
            return jsonify({
                'success': False,
                'message': 'No active parking session found'
            }), 404
        
        # Calculate parking duration and fee
        exit_time = datetime.utcnow()
        duration = (exit_time - booking.entry_time).total_seconds() / 3600  # hours
        
        # Update booking
        booking.status = 'completed'
        booking.exit_time = exit_time
        
        # Update slot status
        if booking.slot:
            booking.slot.status = 'available'
            
            # Update zone available slots
            zone = booking.slot.zone
            zone.available_slots = min(zone.total_slots, zone.available_slots + 1)
        
        # Update entry log
        entry_log = VehicleEntry.query.filter_by(
            booking_id=booking.id
        ).order_by(VehicleEntry.entry_time.desc()).first()
        
        if entry_log:
            entry_log.exit_time = exit_time
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Thank you for visiting! Have a blessed day.',
            'booking': booking.to_dict(),
            'duration_hours': round(duration, 2),
            'parking_fee': booking.parking_fee,
            'payment_status': booking.payment_status
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Exit processing failed',
            'error': str(e)
        }), 500

# ==================== MY PARKING ====================

@parking_bp.route('/parking/my-bookings', methods=['GET'])
def get_my_parking_bookings():
    """Get user's parking bookings"""
    try:
        phone = request.args.get('phone')
        
        if not phone:
            return jsonify({
                'success': False,
                'message': 'Phone number is required'
            }), 400
        
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get bookings
        bookings = ParkingBooking.query.filter_by(user_id=user.id).order_by(
            ParkingBooking.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'bookings': [booking.to_dict() for booking in bookings]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch bookings',
            'error': str(e)
        }), 500

# ==================== SOS & ALERTS ====================

@parking_bp.route('/parking/alert', methods=['POST'])
def create_parking_alert():
    """Create parking alert or SOS"""
    try:
        data = request.get_json()
        
        alert = ParkingAlert(
            alert_type=data.get('alert_type', 'sos'),
            zone_id=data.get('zone_id'),
            slot_id=data.get('slot_id'),
            description=data.get('description'),
            severity=data.get('severity', 'high'),
            status='active',
            reported_by=data.get('reported_by')
        )
        
        db.session.add(alert)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Alert created successfully. Authorities have been notified.',
            'alert': alert.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to create alert',
            'error': str(e)
        }), 500

@parking_bp.route('/parking/alerts', methods=['GET'])
def get_parking_alerts():
    """Get active parking alerts"""
    try:
        status = request.args.get('status', 'active')
        
        alerts = ParkingAlert.query.filter_by(status=status).order_by(
            ParkingAlert.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'alerts': [alert.to_dict() for alert in alerts]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch alerts',
            'error': str(e)
        }), 500

# ==================== HELPER FUNCTIONS ====================

def find_available_slot(vehicle_type, zone_type, booking_date):
    """Find an available parking slot"""
    # Find zone
    zone = ParkingZone.query.filter_by(
        zone_type=zone_type,
        is_active=True
    ).first()
    
    if not zone or zone.available_slots <= 0:
        return None
    
    # Find available slot
    slot = ParkingSlot.query.filter(
        and_(
            ParkingSlot.zone_id == zone.id,
            ParkingSlot.status == 'available',
            or_(
                ParkingSlot.vehicle_type == vehicle_type,
                ParkingSlot.vehicle_type == 'any'
            )
        )
    ).first()
    
    return slot

def get_alternative_zones(preferred_zone_type):
    """Get alternative parking zones when preferred is full"""
    zones = ParkingZone.query.filter(
        and_(
            ParkingZone.is_active == True,
            ParkingZone.available_slots > 0,
            ParkingZone.zone_type != preferred_zone_type
        )
    ).all()
    
    return [zone.to_dict() for zone in zones]

def calculate_parking_fee(vehicle_type, zone_type, is_vip=False):
    """Calculate parking fee based on vehicle and zone type"""
    base_fee = {
        'two_wheeler': 20,
        'four_wheeler': 50
    }
    
    zone_multiplier = {
        'general': 1.0,
        'vip': 3.0,
        'disabled': 0.5,  # Discounted for disabled
        'emergency': 0.0,  # Free for emergency
        'two_wheeler': 1.0,
        'four_wheeler': 1.0
    }
    
    fee = base_fee.get(vehicle_type, 50) * zone_multiplier.get(zone_type, 1.0)
    
    return round(fee, 2)
