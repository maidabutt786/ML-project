#!/usr/bin/env python3
"""
Database recreation script
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app, db
from app import User, Recommendation

def recreate_database():
    """Recreate database with proper schema"""
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Verify the schema
        inspector = db.inspect(db.engine)
        columns = inspector.get_columns('recommendation')
        column_names = [col['name'] for col in columns]
        
        print("Recommendation table columns:")
        for col in columns:
            print(f"  - {col['name']}: {col['type']}")
        
        if 'occasion' in column_names:
            print("\n✓ Occasion column exists!")
        else:
            print("\n✗ Occasion column missing!")
            return False
        
        print("✓ Database recreated successfully with correct schema!")
        return True

if __name__ == "__main__":
    success = recreate_database()
    sys.exit(0 if success else 1)
