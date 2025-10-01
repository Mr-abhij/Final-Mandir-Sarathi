"""
Database migration script to add darshan_type, fee, and preferred_date fields to tokens table
Run this script to update existing database schema
"""

import sqlite3
import os
from datetime import date

def migrate_database():
    """Add new columns to tokens table"""
    
    # Get database path
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'pilgrim_queue.db')
    
    print(f"📦 Connecting to database: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(tokens)")
        columns = [column[1] for column in cursor.fetchall()]
        
        migrations_applied = []
        
        # Add darshan_type column if it doesn't exist
        if 'darshan_type' not in columns:
            print("➕ Adding darshan_type column...")
            cursor.execute("""
                ALTER TABLE tokens 
                ADD COLUMN darshan_type TEXT DEFAULT 'general' NOT NULL
            """)
            migrations_applied.append('darshan_type')
        else:
            print("✓ darshan_type column already exists")
        
        # Add fee column if it doesn't exist
        if 'fee' not in columns:
            print("➕ Adding fee column...")
            cursor.execute("""
                ALTER TABLE tokens 
                ADD COLUMN fee REAL DEFAULT 50.0 NOT NULL
            """)
            migrations_applied.append('fee')
        else:
            print("✓ fee column already exists")
        
        # Add preferred_date column if it doesn't exist
        if 'preferred_date' not in columns:
            print("➕ Adding preferred_date column...")
            cursor.execute("""
                ALTER TABLE tokens 
                ADD COLUMN preferred_date DATE
            """)
            # Update existing records with slot_time date
            cursor.execute("""
                UPDATE tokens 
                SET preferred_date = DATE(slot_time)
                WHERE preferred_date IS NULL
            """)
            migrations_applied.append('preferred_date')
        else:
            print("✓ preferred_date column already exists")
        
        conn.commit()
        
        if migrations_applied:
            print(f"\n✅ Migration completed successfully!")
            print(f"   Applied: {', '.join(migrations_applied)}")
        else:
            print("\n✅ Database schema is already up to date!")
        
        # Display updated schema
        cursor.execute("PRAGMA table_info(tokens)")
        print("\n📋 Updated tokens table schema:")
        for column in cursor.fetchall():
            print(f"   - {column[1]} ({column[2]})")
        
        conn.close()
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        if conn:
            conn.rollback()
            conn.close()
        raise

if __name__ == '__main__':
    print("🔄 Starting database migration...")
    print("=" * 50)
    migrate_database()
    print("=" * 50)
    print("✨ Migration process completed!")
