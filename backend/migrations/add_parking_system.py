"""
Database Migration: Add Smart Parking System Tables
Creates parking zones, slots, bookings, vehicle entries, and alerts tables
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import db, ParkingZone, ParkingSlot, ParkingBooking, VehicleEntry, ParkingAlert
from app import create_app

def create_sample_parking_zones():
    """Create sample parking zones for testing"""
    
    zones_data = [
        {
            'name': 'Main Parking - Zone A',
            'zone_type': 'general',
            'total_slots': 50,
            'available_slots': 50,
            'location_description': 'Near Main Temple Entrance',
            'map_coordinates': '19.0760,72.8777',
            'is_active': True
        },
        {
            'name': 'VIP Parking',
            'zone_type': 'vip',
            'total_slots': 20,
            'available_slots': 20,
            'location_description': 'Adjacent to VIP Darshan Hall',
            'map_coordinates': '19.0761,72.8778',
            'is_active': True
        },
        {
            'name': 'Disabled Parking',
            'zone_type': 'disabled',
            'total_slots': 15,
            'available_slots': 15,
            'location_description': 'Ground Floor - Near Elevator',
            'map_coordinates': '19.0762,72.8779',
            'is_active': True
        },
        {
            'name': 'Emergency Parking',
            'zone_type': 'emergency',
            'total_slots': 10,
            'available_slots': 10,
            'location_description': 'Near Emergency Exit',
            'map_coordinates': '19.0763,72.8780',
            'is_active': True
        },
        {
            'name': 'Two Wheeler Zone',
            'zone_type': 'two_wheeler',
            'total_slots': 100,
            'available_slots': 100,
            'location_description': 'East Side Parking',
            'map_coordinates': '19.0764,72.8781',
            'is_active': True
        },
        {
            'name': 'Main Parking - Zone B',
            'zone_type': 'four_wheeler',
            'total_slots': 80,
            'available_slots': 80,
            'location_description': 'West Side Multi-level Parking',
            'map_coordinates': '19.0765,72.8782',
            'is_active': True
        }
    ]
    
    zones = []
    for zone_data in zones_data:
        zone = ParkingZone(**zone_data)
        db.session.add(zone)
        zones.append(zone)
    
    db.session.flush()
    return zones

def create_sample_parking_slots(zones):
    """Create sample parking slots for each zone"""
    
    slots = []
    
    for zone in zones:
        # Determine slot prefix based on zone type
        prefix_map = {
            'general': 'GA',
            'vip': 'VIP',
            'disabled': 'DIS',
            'emergency': 'EMG',
            'two_wheeler': '2W',
            'four_wheeler': '4W'
        }
        prefix = prefix_map.get(zone.zone_type, 'P')
        
        # Determine vehicle type for slots
        if zone.zone_type == 'two_wheeler':
            vehicle_type = 'two_wheeler'
        elif zone.zone_type == 'four_wheeler':
            vehicle_type = 'four_wheeler'
        else:
            vehicle_type = 'any'
        
        # Create slots for this zone
        for i in range(1, zone.total_slots + 1):
            slot = ParkingSlot(
                slot_number=f'{prefix}-{i:03d}',
                zone_id=zone.id,
                status='available',
                vehicle_type=vehicle_type,
                floor_level=0 if i <= zone.total_slots // 2 else 1,  # Split between ground and first floor
                is_covered=(i % 3 == 0)  # Every 3rd slot is covered
            )
            db.session.add(slot)
            slots.append(slot)
    
    return slots

def run_migration():
    """Run the parking system migration"""
    
    app = create_app()
    
    with app.app_context():
        try:
            print("🚀 Starting Parking System Migration...")
            
            # Create all tables
            print("📋 Creating parking tables...")
            db.create_all()
            
            # Check if zones already exist
            existing_zones = ParkingZone.query.count()
            
            if existing_zones > 0:
                print(f"⚠️  Found {existing_zones} existing parking zones. Skipping sample data creation.")
                print("✅ Migration completed (tables verified)")
                return
            
            # Create sample zones
            print("🏗️  Creating sample parking zones...")
            zones = create_sample_parking_zones()
            print(f"   ✓ Created {len(zones)} parking zones")
            
            # Create sample slots
            print("🅿️  Creating parking slots...")
            slots = create_sample_parking_slots(zones)
            print(f"   ✓ Created {len(slots)} parking slots")
            
            # Commit all changes
            db.session.commit()
            
            # Print summary
            print("\n" + "="*60)
            print("✅ PARKING SYSTEM MIGRATION COMPLETED SUCCESSFULLY!")
            print("="*60)
            print("\n📊 Summary:")
            print(f"   • Parking Zones: {len(zones)}")
            print(f"   • Parking Slots: {len(slots)}")
            print(f"   • Total Capacity: {sum(z.total_slots for z in zones)} vehicles")
            print("\n🎯 Zone Breakdown:")
            for zone in zones:
                print(f"   • {zone.name}: {zone.total_slots} slots ({zone.zone_type})")
            
            print("\n🔗 API Endpoints Available:")
            print("   • GET  /api/parking/availability")
            print("   • POST /api/parking/book")
            print("   • POST /api/parking/entry/anpr")
            print("   • GET  /api/parking/entry/<qr_code>")
            print("   • POST /api/parking/exit")
            print("   • GET  /api/admin/parking/dashboard")
            
            print("\n✨ Parking system is ready to use!")
            print("="*60 + "\n")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Migration failed: {str(e)}")
            raise

if __name__ == '__main__':
    run_migration()
