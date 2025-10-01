"""
Parking Admin Routes for Temple Authorities
Handles parking management, monitoring, and analytics
"""
from flask import Blueprint, request, jsonify, session
from models import db, ParkingZone, ParkingSlot, ParkingBooking, VehicleEntry, ParkingAlert
from datetime import datetime, date, timedelta
from sqlalchemy import and_, or_, func
from functools import wraps

parking_admin_bp = Blueprint('parking_admin', __name__)

# Admin authentication decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Admin authentication required'
            }), 401
        return f(*args, **kwargs)
    return decorated_function

# ==================== PARKING DASHBOARD ====================

@parking_admin_bp.route('/admin/parking/dashboard', methods=['GET'])
@admin_required
def parking_dashboard():
    """Get comprehensive parking dashboard data"""
    try:
        today = date.today()
        
        # Total statistics
        total_zones = ParkingZone.query.filter_by(is_active=True).count()
        total_slots = db.session.query(func.sum(ParkingZone.total_slots)).filter_by(is_active=True).scalar() or 0
        total_available = db.session.query(func.sum(ParkingZone.available_slots)).filter_by(is_active=True).scalar() or 0
        total_occupied = total_slots - total_available
        
        # Today's bookings
        today_bookings = ParkingBooking.query.filter_by(booking_date=today).count()
        active_bookings = ParkingBooking.query.filter_by(status='active').count()
        
        # Revenue
        today_revenue = db.session.query(func.sum(ParkingBooking.parking_fee)).filter(
            and_(
                ParkingBooking.booking_date == today,
                ParkingBooking.payment_status == 'paid'
            )
        ).scalar() or 0
        
        # Zone-wise occupancy
        zones = ParkingZone.query.filter_by(is_active=True).all()
        zone_stats = []
        for zone in zones:
            zone_stats.append({
                'id': zone.id,
                'name': zone.name,
                'zone_type': zone.zone_type,
                'total_slots': zone.total_slots,
                'available_slots': zone.available_slots,
                'occupied_slots': zone.total_slots - zone.available_slots,
                'occupancy_rate': round((zone.total_slots - zone.available_slots) / zone.total_slots * 100, 2) if zone.total_slots > 0 else 0
            })
        
        # Active alerts
        active_alerts = ParkingAlert.query.filter_by(status='active').count()
        critical_alerts = ParkingAlert.query.filter(
            and_(
                ParkingAlert.status == 'active',
                ParkingAlert.severity == 'critical'
            )
        ).count()
        
        # Recent entries (last 10)
        recent_entries = VehicleEntry.query.filter(
            VehicleEntry.entry_time >= datetime.now() - timedelta(hours=2)
        ).order_by(VehicleEntry.entry_time.desc()).limit(10).all()
        
        return jsonify({
            'success': True,
            'dashboard': {
                'overview': {
                    'total_zones': total_zones,
                    'total_slots': total_slots,
                    'total_available': total_available,
                    'total_occupied': total_occupied,
                    'occupancy_rate': round(total_occupied / total_slots * 100, 2) if total_slots > 0 else 0,
                    'today_bookings': today_bookings,
                    'active_bookings': active_bookings,
                    'today_revenue': round(today_revenue, 2)
                },
                'zone_stats': zone_stats,
                'alerts': {
                    'active': active_alerts,
                    'critical': critical_alerts
                },
                'recent_entries': [entry.to_dict() for entry in recent_entries]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch dashboard data',
            'error': str(e)
        }), 500

# ==================== ZONE MANAGEMENT ====================

@parking_admin_bp.route('/admin/parking/zones', methods=['GET', 'POST'])
@admin_required
def manage_zones():
    """Get all zones or create new zone"""
    if request.method == 'GET':
        try:
            zones = ParkingZone.query.all()
            return jsonify({
                'success': True,
                'zones': [zone.to_dict() for zone in zones]
            }), 200
        except Exception as e:
            return jsonify({
                'success': False,
                'message': 'Failed to fetch zones',
                'error': str(e)
            }), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            zone = ParkingZone(
                name=data['name'],
                zone_type=data.get('zone_type', 'general'),
                total_slots=data['total_slots'],
                available_slots=data['total_slots'],
                location_description=data.get('location_description'),
                map_coordinates=data.get('map_coordinates'),
                is_active=data.get('is_active', True)
            )
            
            db.session.add(zone)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Zone created successfully',
                'zone': zone.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to create zone',
                'error': str(e)
            }), 500

@parking_admin_bp.route('/admin/parking/zones/<int:zone_id>', methods=['PUT', 'DELETE'])
@admin_required
def update_delete_zone(zone_id):
    """Update or delete a parking zone"""
    zone = ParkingZone.query.get(zone_id)
    
    if not zone:
        return jsonify({
            'success': False,
            'message': 'Zone not found'
        }), 404
    
    if request.method == 'PUT':
        try:
            data = request.get_json()
            
            zone.name = data.get('name', zone.name)
            zone.zone_type = data.get('zone_type', zone.zone_type)
            zone.total_slots = data.get('total_slots', zone.total_slots)
            zone.location_description = data.get('location_description', zone.location_description)
            zone.map_coordinates = data.get('map_coordinates', zone.map_coordinates)
            zone.is_active = data.get('is_active', zone.is_active)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Zone updated successfully',
                'zone': zone.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to update zone',
                'error': str(e)
            }), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(zone)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Zone deleted successfully'
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to delete zone',
                'error': str(e)
            }), 500

# ==================== SLOT MANAGEMENT ====================

@parking_admin_bp.route('/admin/parking/slots', methods=['GET', 'POST'])
@admin_required
def manage_slots():
    """Get all slots or create new slot"""
    if request.method == 'GET':
        try:
            zone_id = request.args.get('zone_id')
            
            query = ParkingSlot.query
            if zone_id:
                query = query.filter_by(zone_id=zone_id)
            
            slots = query.all()
            return jsonify({
                'success': True,
                'slots': [slot.to_dict() for slot in slots]
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': 'Failed to fetch slots',
                'error': str(e)
            }), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            slot = ParkingSlot(
                slot_number=data['slot_number'],
                zone_id=data['zone_id'],
                status=data.get('status', 'available'),
                vehicle_type=data.get('vehicle_type', 'any'),
                floor_level=data.get('floor_level', 0),
                is_covered=data.get('is_covered', False)
            )
            
            db.session.add(slot)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Slot created successfully',
                'slot': slot.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to create slot',
                'error': str(e)
            }), 500

@parking_admin_bp.route('/admin/parking/slots/<int:slot_id>', methods=['PUT', 'DELETE'])
@admin_required
def update_delete_slot(slot_id):
    """Update or delete a parking slot"""
    slot = ParkingSlot.query.get(slot_id)
    
    if not slot:
        return jsonify({
            'success': False,
            'message': 'Slot not found'
        }), 404
    
    if request.method == 'PUT':
        try:
            data = request.get_json()
            
            old_status = slot.status
            new_status = data.get('status', slot.status)
            
            slot.slot_number = data.get('slot_number', slot.slot_number)
            slot.status = new_status
            slot.vehicle_type = data.get('vehicle_type', slot.vehicle_type)
            slot.floor_level = data.get('floor_level', slot.floor_level)
            slot.is_covered = data.get('is_covered', slot.is_covered)
            
            # Update zone available slots if status changed
            if old_status != new_status:
                zone = slot.zone
                if old_status == 'available' and new_status != 'available':
                    zone.available_slots = max(0, zone.available_slots - 1)
                elif old_status != 'available' and new_status == 'available':
                    zone.available_slots = min(zone.total_slots, zone.available_slots + 1)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Slot updated successfully',
                'slot': slot.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to update slot',
                'error': str(e)
            }), 500
    
    elif request.method == 'DELETE':
        try:
            # Update zone available slots
            if slot.status == 'available':
                zone = slot.zone
                zone.available_slots = max(0, zone.available_slots - 1)
                zone.total_slots = max(0, zone.total_slots - 1)
            
            db.session.delete(slot)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Slot deleted successfully'
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': 'Failed to delete slot',
                'error': str(e)
            }), 500

# ==================== BOOKING MANAGEMENT ====================

@parking_admin_bp.route('/admin/parking/bookings', methods=['GET'])
@admin_required
def get_all_bookings():
    """Get all parking bookings with filters"""
    try:
        # Query parameters
        status = request.args.get('status')
        booking_date = request.args.get('booking_date')
        zone_id = request.args.get('zone_id')
        vehicle_number = request.args.get('vehicle_number')
        
        query = ParkingBooking.query
        
        if status:
            query = query.filter_by(status=status)
        if booking_date:
            query = query.filter_by(booking_date=datetime.fromisoformat(booking_date).date())
        if zone_id:
            query = query.join(ParkingSlot).filter(ParkingSlot.zone_id == zone_id)
        if vehicle_number:
            query = query.filter(ParkingBooking.vehicle_number.ilike(f'%{vehicle_number}%'))
        
        bookings = query.order_by(ParkingBooking.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'bookings': [booking.to_dict() for booking in bookings],
            'count': len(bookings)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch bookings',
            'error': str(e)
        }), 500

@parking_admin_bp.route('/admin/parking/bookings/<int:booking_id>/cancel', methods=['POST'])
@admin_required
def cancel_booking(booking_id):
    """Cancel a parking booking"""
    try:
        booking = ParkingBooking.query.get(booking_id)
        
        if not booking:
            return jsonify({
                'success': False,
                'message': 'Booking not found'
            }), 404
        
        if booking.status == 'completed':
            return jsonify({
                'success': False,
                'message': 'Cannot cancel completed booking'
            }), 400
        
        # Update booking status
        booking.status = 'cancelled'
        
        # Free up the slot
        if booking.slot:
            booking.slot.status = 'available'
            zone = booking.slot.zone
            zone.available_slots = min(zone.total_slots, zone.available_slots + 1)
        
        # Refund if paid
        if booking.payment_status == 'paid':
            booking.payment_status = 'refunded'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Booking cancelled successfully',
            'booking': booking.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to cancel booking',
            'error': str(e)
        }), 500

# ==================== ALERT MANAGEMENT ====================

@parking_admin_bp.route('/admin/parking/alerts', methods=['GET'])
@admin_required
def get_all_alerts():
    """Get all parking alerts"""
    try:
        status = request.args.get('status', 'active')
        severity = request.args.get('severity')
        
        query = ParkingAlert.query
        
        if status:
            query = query.filter_by(status=status)
        if severity:
            query = query.filter_by(severity=severity)
        
        alerts = query.order_by(ParkingAlert.created_at.desc()).all()
        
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

@parking_admin_bp.route('/admin/parking/alerts/<int:alert_id>/resolve', methods=['POST'])
@admin_required
def resolve_alert(alert_id):
    """Resolve a parking alert"""
    try:
        alert = ParkingAlert.query.get(alert_id)
        
        if not alert:
            return jsonify({
                'success': False,
                'message': 'Alert not found'
            }), 404
        
        alert.status = 'resolved'
        alert.resolved_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Alert resolved successfully',
            'alert': alert.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to resolve alert',
            'error': str(e)
        }), 500

# ==================== ANALYTICS ====================

@parking_admin_bp.route('/admin/parking/analytics', methods=['GET'])
@admin_required
def parking_analytics():
    """Get parking analytics and reports"""
    try:
        # Date range
        days = int(request.args.get('days', 7))
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        # Daily bookings trend
        daily_bookings = db.session.query(
            ParkingBooking.booking_date,
            func.count(ParkingBooking.id).label('count')
        ).filter(
            ParkingBooking.booking_date.between(start_date, end_date)
        ).group_by(ParkingBooking.booking_date).all()
        
        # Revenue trend
        daily_revenue = db.session.query(
            ParkingBooking.booking_date,
            func.sum(ParkingBooking.parking_fee).label('revenue')
        ).filter(
            and_(
                ParkingBooking.booking_date.between(start_date, end_date),
                ParkingBooking.payment_status == 'paid'
            )
        ).group_by(ParkingBooking.booking_date).all()
        
        # Vehicle type distribution
        vehicle_distribution = db.session.query(
            ParkingBooking.vehicle_type,
            func.count(ParkingBooking.id).label('count')
        ).filter(
            ParkingBooking.booking_date.between(start_date, end_date)
        ).group_by(ParkingBooking.vehicle_type).all()
        
        # Zone popularity
        zone_popularity = db.session.query(
            ParkingZone.name,
            func.count(ParkingBooking.id).label('bookings')
        ).join(ParkingSlot).join(ParkingBooking).filter(
            ParkingBooking.booking_date.between(start_date, end_date)
        ).group_by(ParkingZone.name).all()
        
        # Peak hours
        peak_hours = db.session.query(
            func.extract('hour', ParkingBooking.entry_time).label('hour'),
            func.count(ParkingBooking.id).label('count')
        ).filter(
            and_(
                ParkingBooking.entry_time.isnot(None),
                ParkingBooking.booking_date.between(start_date, end_date)
            )
        ).group_by('hour').order_by('count').all()
        
        return jsonify({
            'success': True,
            'analytics': {
                'daily_bookings': [{'date': str(d), 'count': c} for d, c in daily_bookings],
                'daily_revenue': [{'date': str(d), 'revenue': float(r or 0)} for d, r in daily_revenue],
                'vehicle_distribution': [{'type': v, 'count': c} for v, c in vehicle_distribution],
                'zone_popularity': [{'zone': z, 'bookings': b} for z, b in zone_popularity],
                'peak_hours': [{'hour': int(h) if h else 0, 'count': c} for h, c in peak_hours]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch analytics',
            'error': str(e)
        }), 500

# ==================== VEHICLE ENTRY LOGS ====================

@parking_admin_bp.route('/admin/parking/entry-logs', methods=['GET'])
@admin_required
def get_entry_logs():
    """Get vehicle entry logs"""
    try:
        # Query parameters
        entry_type = request.args.get('entry_type')
        is_authorized = request.args.get('is_authorized')
        limit = int(request.args.get('limit', 50))
        
        query = VehicleEntry.query
        
        if entry_type:
            query = query.filter_by(entry_type=entry_type)
        if is_authorized is not None:
            query = query.filter_by(is_authorized=is_authorized.lower() == 'true')
        
        logs = query.order_by(VehicleEntry.entry_time.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'logs': [log.to_dict() for log in logs]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch entry logs',
            'error': str(e)
        }), 500
