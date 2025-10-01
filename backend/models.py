"""
Database models for Pilgrim Queue Management System
Defines SQLAlchemy models for User, Token, and Admin tables
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import random
import string
import qrcode
from PIL import Image
import base64
import io
import os

db = SQLAlchemy()

class User(db.Model):
    """User model for pilgrims"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=True, index=True)  # Optional email field
    id_proof = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    tokens = db.relationship('Token', backref='user', lazy='dynamic')
    parking_bookings = db.relationship('ParkingBooking', backref='user', lazy='dynamic')
    
    def to_dict(self):
        """Convert user object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'id_proof': self.id_proof,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<User {self.name}>'

class Token(db.Model):
    """Token model for darshan bookings"""
    __tablename__ = 'tokens'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    slot_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum('upcoming', 'checked-in', 'completed'), 
                      default='upcoming', nullable=False)
    qr_code = db.Column(db.String(100), unique=True, nullable=False)
    member_count = db.Column(db.Integer, default=1, nullable=False)
    darshan_type = db.Column(db.Enum('general', 'vip', 'special'), default='general', nullable=False)
    fee = db.Column(db.Float, default=0.0, nullable=False)
    preferred_date = db.Column(db.Date, nullable=False)
    specially_abled = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)  # Added index for daily filtering
    checked_in_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Relationship with parking
    parking_booking = db.relationship('ParkingBooking', backref='darshan_token', lazy='dynamic')
    
    def generate_qr_code(self):
        """Generate a unique QR code string and create scannable QR image with full URL"""
        # Generate unique token ID
        prefix = "PILGRIM"
        random_string = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        token_id = f"{prefix}_{random_string}_{self.id if self.id else 'NEW'}"
        
        # Create full URL for QR code
        base_url = "http://localhost:5000"  # You can make this configurable via environment variable
        qr_url = f"{base_url}/checkin/{token_id}"
        
        # Create QR code instance with optimal settings for scanning
        qr = qrcode.QRCode(
            version=1,  # Controls size (1 is smallest)
            error_correction=qrcode.constants.ERROR_CORRECT_M,  # Medium error correction
            box_size=10,  # Size of each box in pixels
            border=4,  # Border size in boxes
        )
        
        # Add URL data to QR code instead of just token ID
        qr.add_data(qr_url)
        qr.make(fit=True)
        
        # Create black and white image
        qr_image = qr.make_image(
            fill_color="black",  # QR code color
            back_color="white"   # Background color
        )
        
        # Ensure static directory exists
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'qrs')
        os.makedirs(static_dir, exist_ok=True)
        
        # Save PNG file
        file_name = f"{token_id}.png"
        file_path = os.path.join(static_dir, file_name)
        qr_image.save(file_path, 'PNG')
        
        # Return the token ID (which is used to reference the QR code)
        return token_id
    
    def get_qr_data(self):
        """Get QR code data including URL and base64 encoded image"""
        if not self.qr_code:
            return None
        
        # Generate file paths
        file_name = f"{self.qr_code}.png"
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'qrs')
        file_path = os.path.join(static_dir, file_name)
        
        # Check if file exists
        if not os.path.exists(file_path):
            # Regenerate QR code if file doesn't exist
            self.generate_qr_code()
        
        # Read image and convert to base64
        try:
            with open(file_path, 'rb') as img_file:
                img_data = img_file.read()
                base64_string = base64.b64encode(img_data).decode('utf-8')
                
            return {
                "qr_url": f"/static/qrs/{file_name}",
                "qr_base64": f"data:image/png;base64,{base64_string}"
            }
        except Exception as e:
            print(f"Error reading QR code file: {e}")
            return None
    
    def to_dict(self):
        """Convert token object to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'slot_time': self.slot_time.isoformat() if self.slot_time else None,
            'status': self.status,
            'qr_code': self.qr_code,
            'member_count': self.member_count,
            'darshan_type': self.darshan_type,
            'fee': self.fee,
            'preferred_date': self.preferred_date.isoformat() if self.preferred_date else None,
            'specially_abled': self.specially_abled,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'checked_in_at': self.checked_in_at.isoformat() if self.checked_in_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'user_name': self.user.name if self.user else None,
            'user_phone': self.user.phone if self.user else None
        }
    
    def check_in(self):
        """Mark token as checked-in"""
        self.status = 'checked-in'
        self.checked_in_at = datetime.utcnow()
        
    def complete(self):
        """Mark token as completed"""
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
    
    def __repr__(self):
        return f'<Token {self.qr_code}>'

class Admin(db.Model):
    """Admin model for temple authorities"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
    
    def to_dict(self):
        """Convert admin object to dictionary (without password)"""
        return {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<Admin {self.username}>'

class ParkingZone(db.Model):
    """Parking Zone model for different parking areas"""
    __tablename__ = 'parking_zones'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    zone_type = db.Column(db.Enum('general', 'vip', 'disabled', 'emergency', 'two_wheeler', 'four_wheeler'), 
                          default='general', nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    location_description = db.Column(db.String(255), nullable=True)
    map_coordinates = db.Column(db.String(100), nullable=True)  # JSON string for lat,lng
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    slots = db.relationship('ParkingSlot', backref='zone', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert zone object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'zone_type': self.zone_type,
            'total_slots': self.total_slots,
            'available_slots': self.available_slots,
            'occupancy_rate': round((self.total_slots - self.available_slots) / self.total_slots * 100, 2) if self.total_slots > 0 else 0,
            'location_description': self.location_description,
            'map_coordinates': self.map_coordinates,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<ParkingZone {self.name}>'

class ParkingSlot(db.Model):
    """Parking Slot model for individual parking spaces"""
    __tablename__ = 'parking_slots'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    slot_number = db.Column(db.String(20), nullable=False, unique=True)
    zone_id = db.Column(db.Integer, db.ForeignKey('parking_zones.id'), nullable=False)
    status = db.Column(db.Enum('available', 'occupied', 'reserved', 'maintenance'), 
                      default='available', nullable=False)
    vehicle_type = db.Column(db.Enum('two_wheeler', 'four_wheeler', 'any'), 
                            default='any', nullable=False)
    floor_level = db.Column(db.Integer, default=0, nullable=False)
    is_covered = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    bookings = db.relationship('ParkingBooking', backref='slot', lazy='dynamic')
    
    def to_dict(self):
        """Convert slot object to dictionary"""
        return {
            'id': self.id,
            'slot_number': self.slot_number,
            'zone_id': self.zone_id,
            'zone_name': self.zone.name if self.zone else None,
            'status': self.status,
            'vehicle_type': self.vehicle_type,
            'floor_level': self.floor_level,
            'is_covered': self.is_covered,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ParkingSlot {self.slot_number}>'

class ParkingBooking(db.Model):
    """Parking Booking model for reserved parking slots"""
    __tablename__ = 'parking_bookings'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token_id = db.Column(db.Integer, db.ForeignKey('tokens.id'), nullable=True)  # Link to darshan token
    slot_id = db.Column(db.Integer, db.ForeignKey('parking_slots.id'), nullable=True)
    vehicle_number = db.Column(db.String(20), nullable=False, index=True)
    vehicle_type = db.Column(db.Enum('two_wheeler', 'four_wheeler'), nullable=False)
    booking_date = db.Column(db.Date, nullable=False, index=True)
    entry_time = db.Column(db.DateTime, nullable=True)
    exit_time = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.Enum('reserved', 'active', 'completed', 'cancelled'), 
                      default='reserved', nullable=False)
    qr_code = db.Column(db.String(100), unique=True, nullable=False)
    parking_fee = db.Column(db.Float, default=0.0, nullable=False)
    payment_status = db.Column(db.Enum('pending', 'paid', 'refunded'), 
                              default='pending', nullable=False)
    is_vip = db.Column(db.Boolean, default=False, nullable=False)
    is_emergency = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def generate_parking_qr(self):
        """Generate a unique QR code for parking entry"""
        prefix = "PARKING"
        random_string = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        parking_token = f"{prefix}_{random_string}_{self.id if self.id else 'NEW'}"
        
        # Create full URL for QR code
        base_url = "http://localhost:5000"
        qr_url = f"{base_url}/parking/entry/{parking_token}"
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        
        qr.add_data(qr_url)
        qr.make(fit=True)
        
        qr_image = qr.make_image(fill_color="black", back_color="white")
        
        # Ensure static directory exists
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'parking_qrs')
        os.makedirs(static_dir, exist_ok=True)
        
        # Save PNG file
        file_name = f"{parking_token}.png"
        file_path = os.path.join(static_dir, file_name)
        qr_image.save(file_path, 'PNG')
        
        return parking_token
    
    def get_parking_qr_data(self):
        """Get parking QR code data"""
        if not self.qr_code:
            return None
        
        file_name = f"{self.qr_code}.png"
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'parking_qrs')
        file_path = os.path.join(static_dir, file_name)
        
        if not os.path.exists(file_path):
            self.generate_parking_qr()
        
        try:
            with open(file_path, 'rb') as img_file:
                img_data = img_file.read()
                base64_string = base64.b64encode(img_data).decode('utf-8')
                
            return {
                "qr_url": f"/static/parking_qrs/{file_name}",
                "qr_base64": f"data:image/png;base64,{base64_string}"
            }
        except Exception as e:
            print(f"Error reading parking QR code file: {e}")
            return None
    
    def to_dict(self):
        """Convert booking object to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'token_id': self.token_id,
            'slot_id': self.slot_id,
            'slot_number': self.slot.slot_number if self.slot else None,
            'zone_name': self.slot.zone.name if self.slot and self.slot.zone else None,
            'vehicle_number': self.vehicle_number,
            'vehicle_type': self.vehicle_type,
            'booking_date': self.booking_date.isoformat() if self.booking_date else None,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'status': self.status,
            'qr_code': self.qr_code,
            'parking_fee': self.parking_fee,
            'payment_status': self.payment_status,
            'is_vip': self.is_vip,
            'is_emergency': self.is_emergency,
            'user_name': self.user.name if self.user else None,
            'user_phone': self.user.phone if self.user else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ParkingBooking {self.vehicle_number}>'

class VehicleEntry(db.Model):
    """Vehicle Entry Log for ANPR tracking"""
    __tablename__ = 'vehicle_entries'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    vehicle_number = db.Column(db.String(20), nullable=False, index=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('parking_bookings.id'), nullable=True)
    entry_type = db.Column(db.Enum('anpr', 'qr', 'manual'), default='manual', nullable=False)
    entry_gate = db.Column(db.String(50), nullable=True)
    entry_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    exit_time = db.Column(db.DateTime, nullable=True)
    image_path = db.Column(db.String(255), nullable=True)  # Store ANPR captured image
    confidence_score = db.Column(db.Float, nullable=True)  # ANPR confidence
    is_authorized = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert entry log to dictionary"""
        return {
            'id': self.id,
            'vehicle_number': self.vehicle_number,
            'booking_id': self.booking_id,
            'entry_type': self.entry_type,
            'entry_gate': self.entry_gate,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'image_path': self.image_path,
            'confidence_score': self.confidence_score,
            'is_authorized': self.is_authorized,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<VehicleEntry {self.vehicle_number}>'

class ParkingAlert(db.Model):
    """Parking Alerts and SOS model"""
    __tablename__ = 'parking_alerts'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    alert_type = db.Column(db.Enum('full', 'maintenance', 'sos', 'security', 'fire', 'medical'), 
                          nullable=False)
    zone_id = db.Column(db.Integer, db.ForeignKey('parking_zones.id'), nullable=True)
    slot_id = db.Column(db.Integer, db.ForeignKey('parking_slots.id'), nullable=True)
    description = db.Column(db.Text, nullable=True)
    severity = db.Column(db.Enum('low', 'medium', 'high', 'critical'), default='medium', nullable=False)
    status = db.Column(db.Enum('active', 'acknowledged', 'resolved'), default='active', nullable=False)
    reported_by = db.Column(db.String(100), nullable=True)  # User phone or admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    def to_dict(self):
        """Convert alert to dictionary"""
        return {
            'id': self.id,
            'alert_type': self.alert_type,
            'zone_id': self.zone_id,
            'zone_name': self.zone.name if self.zone else None,
            'slot_id': self.slot_id,
            'slot_number': self.slot.slot_number if self.slot else None,
            'description': self.description,
            'severity': self.severity,
            'status': self.status,
            'reported_by': self.reported_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }
    
    def __repr__(self):
        return f'<ParkingAlert {self.alert_type} - {self.severity}>'