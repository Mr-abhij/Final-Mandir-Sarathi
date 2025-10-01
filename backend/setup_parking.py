"""
Quick Setup Script for Smart Parking System
Run this to initialize the parking system with sample data
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, ParkingZone, ParkingSlot, User
from datetime import date

def setup_parking_system():
    """Initialize parking system with sample data"""
    
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*70)
        print("🚗 SMART PARKING SYSTEM SETUP")
        print("="*70 + "\n")
        
        try:
            # Create tables
            print("📋 Step 1: Creating database tables...")
            db.create_all()
            print("   ✓ Tables created successfully\n")
            
            # Check if zones already exist
            existing_zones = ParkingZone.query.count()
            if existing_zones > 0:
                print(f"⚠️  Found {existing_zones} existing parking zones.")
                response = input("   Do you want to reset and recreate? (yes/no): ")
                if response.lower() != 'yes':
                    print("   Setup cancelled. Existing data preserved.")
                    return
                
                # Clear existing data
                print("   🗑️  Clearing existing parking data...")
                ParkingSlot.query.delete()
                ParkingZone.query.delete()
                db.session.commit()
                print("   ✓ Existing data cleared\n")
            
            # Create parking zones
            print("🏗️  Step 2: Creating parking zones...")
            zones_data = [
                {
                    'name': 'Main Parking - Zone A',
                    'zone_type': 'general',
                    'total_slots': 50,
                    'location_description': 'Near Main Temple Entrance, Ground Floor',
                    'map_coordinates': '19.0760,72.8777'
                },
                {
                    'name': 'VIP Parking',
                    'zone_type': 'vip',
                    'total_slots': 20,
                    'location_description': 'Adjacent to VIP Darshan Hall, Covered Area',
                    'map_coordinates': '19.0761,72.8778'
                },
                {
                    'name': 'Disabled Parking',
                    'zone_type': 'disabled',
                    'total_slots': 15,
                    'location_description': 'Ground Floor - Near Elevator & Ramps',
                    'map_coordinates': '19.0762,72.8779'
                },
                {
                    'name': 'Emergency Parking',
                    'zone_type': 'emergency',
                    'total_slots': 10,
                    'location_description': 'Near Emergency Exit & Medical Room',
                    'map_coordinates': '19.0763,72.8780'
                },
                {
                    'name': 'Two Wheeler Zone',
                    'zone_type': 'two_wheeler',
                    'total_slots': 100,
                    'location_description': 'East Side Parking, Open Area',
                    'map_coordinates': '19.0764,72.8781'
                },
                {
                    'name': 'Main Parking - Zone B',
                    'zone_type': 'four_wheeler',
                    'total_slots': 80,
                    'location_description': 'West Side Multi-level Parking',
                    'map_coordinates': '19.0765,72.8782'
                }
            ]
            
            zones = []
            for zone_data in zones_data:
                zone = ParkingZone(
                    name=zone_data['name'],
                    zone_type=zone_data['zone_type'],
                    total_slots=zone_data['total_slots'],
                    available_slots=zone_data['total_slots'],
                    location_description=zone_data['location_description'],
                    map_coordinates=zone_data['map_coordinates'],
                    is_active=True
                )
                db.session.add(zone)
                zones.append(zone)
                print(f"   ✓ Created: {zone_data['name']} ({zone_data['total_slots']} slots)")
            
            db.session.flush()
            print(f"\n   ✓ Total zones created: {len(zones)}\n")
            
            # Create parking slots
            print("🅿️  Step 3: Creating parking slots...")
            total_slots = 0
            
            prefix_map = {
                'general': 'GA',
                'vip': 'VIP',
                'disabled': 'DIS',
                'emergency': 'EMG',
                'two_wheeler': '2W',
                'four_wheeler': '4W'
            }
            
            for zone in zones:
                prefix = prefix_map.get(zone.zone_type, 'P')
                
                # Determine vehicle type
                if zone.zone_type == 'two_wheeler':
                    vehicle_type = 'two_wheeler'
                elif zone.zone_type == 'four_wheeler':
                    vehicle_type = 'four_wheeler'
                else:
                    vehicle_type = 'any'
                
                # Create slots
                for i in range(1, zone.total_slots + 1):
                    slot = ParkingSlot(
                        slot_number=f'{prefix}-{i:03d}',
                        zone_id=zone.id,
                        status='available',
                        vehicle_type=vehicle_type,
                        floor_level=0 if i <= zone.total_slots // 2 else 1,
                        is_covered=(i % 3 == 0)  # Every 3rd slot is covered
                    )
                    db.session.add(slot)
                    total_slots += 1
                
                print(f"   ✓ Created {zone.total_slots} slots for {zone.name}")
            
            db.session.commit()
            print(f"\n   ✓ Total slots created: {total_slots}\n")
            
            # Create sample user for testing
            print("👤 Step 4: Creating sample test user...")
            test_user = User.query.filter_by(phone='+919876543210').first()
            if not test_user:
                test_user = User(
                    name='Test User',
                    phone='+919876543210',
                    email='test@example.com',
                    id_proof='TEST123456'
                )
                db.session.add(test_user)
                db.session.commit()
                print("   ✓ Test user created (Phone: +919876543210)\n")
            else:
                print("   ✓ Test user already exists\n")
            
            # Print summary
            print("="*70)
            print("✅ PARKING SYSTEM SETUP COMPLETED SUCCESSFULLY!")
            print("="*70)
            print("\n📊 Summary:")
            print(f"   • Parking Zones: {len(zones)}")
            print(f"   • Parking Slots: {total_slots}")
            print(f"   • Total Capacity: {sum(z.total_slots for z in zones)} vehicles")
            
            print("\n🎯 Zone Breakdown:")
            for zone in zones:
                print(f"   • {zone.name}: {zone.total_slots} slots ({zone.zone_type})")
            
            print("\n🔗 API Endpoints:")
            print("   User APIs:")
            print("   • GET  http://localhost:5000/api/parking/availability")
            print("   • POST http://localhost:5000/api/parking/book")
            print("   • POST http://localhost:5000/api/parking/entry/anpr")
            print("   • GET  http://localhost:5000/api/parking/entry/<qr_code>")
            print("   • POST http://localhost:5000/api/parking/exit")
            print("\n   Admin APIs:")
            print("   • GET  http://localhost:5000/api/admin/parking/dashboard")
            print("   • GET  http://localhost:5000/api/admin/parking/zones")
            print("   • GET  http://localhost:5000/api/admin/parking/bookings")
            print("   • GET  http://localhost:5000/api/admin/parking/analytics")
            
            print("\n🧪 Test User Credentials:")
            print("   • Phone: +919876543210")
            print("   • Name: Test User")
            print("   • Email: test@example.com")
            
            print("\n📖 Next Steps:")
            print("   1. Start the Flask backend: python app.py")
            print("   2. Start the frontend: npm run dev")
            print("   3. Access parking booking at: /parking/book")
            print("   4. View parking map at: /parking/map")
            print("   5. Admin dashboard at: /admin/parking")
            
            print("\n📚 Documentation:")
            print("   • Read PARKING_SYSTEM_GUIDE.md for detailed usage")
            print("   • API documentation in the guide")
            print("   • Frontend components in src/components/parking/")
            
            print("\n✨ Parking system is ready to use!")
            print("="*70 + "\n")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Setup failed: {str(e)}")
            print("   Please check the error and try again.\n")
            raise

if __name__ == '__main__':
    setup_parking_system()
