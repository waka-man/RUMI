#!/usr/bin/env python3
"""
Add existing test user (test2@example.com) to the Test Feature 2 Household
Household id to add to: 8d610048-34a0-42f3-909a-2d0efe63bdf4
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Household, HouseholdMember
import uuid

TARGET_HOUSEHOLD_ID = '8d610048-34a0-42f3-909a-2d0efe63bdf4'
TEST_USER_EMAIL = 'test2@example.com'


def main():
    app = create_app()
    with app.app_context():
        household = Household.query.get(TARGET_HOUSEHOLD_ID)
        if not household:
            print(f"✗ Household {TARGET_HOUSEHOLD_ID} not found")
            return 1
        user = User.query.filter_by(email=TEST_USER_EMAIL).first()
        if not user:
            print(f"✗ User {TEST_USER_EMAIL} not found")
            return 1
        # Check membership
        membership = HouseholdMember.query.filter_by(household_id=household.id, user_id=user.id).first()
        if membership:
            print(f"✓ User {user.email} already member of household {household.name} ({household.id})")
            return 0
        member = HouseholdMember(id=str(uuid.uuid4()), household_id=household.id, user_id=user.id, role='member')
        db.session.add(member)
        db.session.commit()
        print(f"✓ Added {user.email} to household {household.name} ({household.id})")
        # Show members
        members = HouseholdMember.query.filter_by(household_id=household.id).all()
        print(f"Household now has {len(members)} member(s):")
        for m in members:
            u = User.query.get(m.user_id)
            print(f" - {u.name} ({u.email}) - {m.role}")
        return 0

if __name__ == '__main__':
    sys.exit(main())
