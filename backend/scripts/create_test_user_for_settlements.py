#!/usr/bin/env python3
"""
Create a second test user and add them to the test household for settlement testing
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Household, HouseholdMember
import uuid

def create_test_user():
    """Create a second test user and add to first household"""
    app = create_app()
    
    with app.app_context():
        # Check if test2 user already exists
        existing_user = User.query.filter_by(email='test2@example.com').first()
        if existing_user:
            print(f"✓ Test user 2 already exists: {existing_user.id}")
            user = existing_user
        else:
            # Create second test user
            user = User(
                id=str(uuid.uuid4()),
                email='test2@example.com',
                name='Test User 2',
                username='testuser2',
                email_verified=True,
                profile_completed=True
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            print(f"✓ Created test user 2: {user.id} ({user.email})")
        
        # Get the first household
        household = Household.query.first()
        if not household:
            print("✗ No household found. Please create a household first.")
            return
        
        print(f"✓ Found household: {household.id} ({household.name})")
        
        # Check if user is already a member
        existing_membership = HouseholdMember.query.filter_by(
            household_id=household.id,
            user_id=user.id
        ).first()
        
        if existing_membership:
            print(f"✓ User is already a member of household")
        else:
            # Add user to household
            member = HouseholdMember(
                id=str(uuid.uuid4()),
                household_id=household.id,
                user_id=user.id,
                role='member'
            )
            db.session.add(member)
            db.session.commit()
            print(f"✓ Added user to household as member")
        
        # Show all household members
        members = HouseholdMember.query.filter_by(household_id=household.id).all()
        print(f"\n✓ Household now has {len(members)} member(s):")
        for m in members:
            user_obj = User.query.get(m.user_id)
            print(f"  - {user_obj.name} ({user_obj.email}) - {m.role}")
        
        print("\n✅ Setup complete! You can now test settlements between users.")

if __name__ == '__main__':
    create_test_user()
