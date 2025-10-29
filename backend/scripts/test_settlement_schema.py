#!/usr/bin/env python3
"""
Test script to verify Settlement workflow migration
Checks if all new fields and tables exist in the database
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import Settlement
from sqlalchemy import inspect

def test_settlement_schema():
    """Test if Settlement table has all the new fields"""
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        # Get Settlement table columns
        settlement_columns = {col['name']: col for col in inspector.get_columns('settlements')}
        
        print("=" * 60)
        print("SETTLEMENT WORKFLOW MIGRATION TEST")
        print("=" * 60)
        print()
        
        # Required new fields
        required_fields = {
            'status': 'String(20)',
            'payment_method': 'String(50)',
            'payment_reference': 'String(255)',
            'proof_url': 'String(500)',
            'notes': 'Text',
            'confirmed_at': 'DateTime',
            'completed_at': 'DateTime',
            'cancelled_at': 'DateTime',
            'cancelled_by': 'String(36)',
            'cancellation_reason': 'Text',
            'created_by': 'String(36)',
            'updated_at': 'DateTime',
        }
        
        # Existing fields that should still be there
        existing_fields = {
            'id': 'String(36)',
            'household_id': 'String(36)',
            'from_user': 'String(36)',
            'to_user': 'String(36)',
            'amount': 'Numeric',
            'period_start': 'Date',
            'period_end': 'Date',
            'settled_at': 'DateTime',
            'confirmed_by': 'JSON',
        }
        
        all_fields = {**existing_fields, **required_fields}
        
        print("✓ Settlement Table Found")
        print(f"  Total columns: {len(settlement_columns)}")
        print()
        
        # Check each required field
        print("FIELD VERIFICATION:")
        print("-" * 60)
        
        missing_fields = []
        for field_name, field_type in all_fields.items():
            if field_name in settlement_columns:
                col_info = settlement_columns[field_name]
                nullable = "NULL" if col_info['nullable'] else "NOT NULL"
                print(f"  ✓ {field_name:25} {str(col_info['type']):20} {nullable}")
            else:
                print(f"  ✗ {field_name:25} MISSING")
                missing_fields.append(field_name)
        
        print()
        print("=" * 60)
        
        if missing_fields:
            print(f"❌ FAILED: {len(missing_fields)} field(s) missing:")
            for field in missing_fields:
                print(f"   - {field}")
            return False
        else:
            print("✅ SUCCESS: All settlement fields present!")
            print()
            
            # Check for SettlementComment table
            tables = inspector.get_table_names()
            if 'settlement_comments' in tables:
                comment_columns = inspector.get_columns('settlement_comments')
                print(f"✓ SettlementComment table found ({len(comment_columns)} columns)")
                for col in comment_columns:
                    nullable = "NULL" if col['nullable'] else "NOT NULL"
                    print(f"  - {col['name']:20} {str(col['type']):20} {nullable}")
            else:
                print("⚠ SettlementComment table not found (optional for MVP)")
            
            print()
            print("=" * 60)
            print("MIGRATION TEST PASSED ✅")
            print("=" * 60)
            return True

if __name__ == '__main__':
    try:
        success = test_settlement_schema()
        sys.exit(0 if success else 1)
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ ERROR: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)
