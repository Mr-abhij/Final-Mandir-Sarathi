"""
Quick database check script
Verifies if the new columns exist and runs migration if needed
"""

import sqlite3
import os
import sys

def check_and_migrate():
    """Check database schema and migrate if needed"""
    
    db_path = os.path.join(os.path.dirname(__file__), 'pilgrim_queue.db')
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        print(f"   Expected at: {db_path}")
        print("\n💡 Run the Flask app first to create the database:")
        print("   python app.py")
        return False
    
    print(f"✅ Database found at: {db_path}\n")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tokens table schema
        cursor.execute("PRAGMA table_info(tokens)")
        columns = {column[1]: column[2] for column in cursor.fetchall()}
        
        print("📋 Current tokens table columns:")
        for col_name, col_type in columns.items():
            print(f"   ✓ {col_name} ({col_type})")
        
        # Check for new columns
        required_columns = {
            'darshan_type': 'TEXT',
            'fee': 'REAL',
            'preferred_date': 'DATE'
        }
        
        missing_columns = []
        for col_name in required_columns:
            if col_name not in columns:
                missing_columns.append(col_name)
        
        if missing_columns:
            print(f"\n⚠️  Missing columns: {', '.join(missing_columns)}")
            print("\n🔧 Running migration...")
            
            # Run migration
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'migrations'))
            from add_darshan_fields import migrate_database
            migrate_database()
            
            print("\n✅ Migration completed!")
        else:
            print("\n✅ All required columns exist!")
            print("   Database is ready for the new booking features.")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("🔍 Database Schema Check")
    print("=" * 60)
    check_and_migrate()
    print("=" * 60)
