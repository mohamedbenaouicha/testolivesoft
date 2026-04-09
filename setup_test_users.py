"""
Setup test users with known passwords for testing.
Run this ONCE before testing the login flow.
"""
import json
from pathlib import Path
from utils.auth import hash_password

TEST_USERS = [
    {
        "id": "test-admin-001",
        "name": "Test Admin",
        "email": "admin@test.com",
        "password": "admin123",  # Plain text - will be hashed
        "role": "ADMIN",
        "organizationId": None,
        "status": "ACTIVE",
        "inviteToken": None,
        "inviteExpiresAt": None,
        "createdAt": "2026-04-09T00:00:00+00:00",
        "updatedAt": "2026-04-09T00:00:00+00:00",
        "resetToken": None,
        "resetExpiresAt": None,
    },
    {
        "id": "test-user-001",
        "name": "Test User",
        "email": "user@test.com",
        "password": "user123",  # Plain text - will be hashed
        "role": "MEMBER",
        "organizationId": "test-org-001",
        "status": "ACTIVE",
        "inviteToken": None,
        "inviteExpiresAt": None,
        "createdAt": "2026-04-09T00:00:00+00:00",
        "updatedAt": "2026-04-09T00:00:00+00:00",
        "resetToken": None,
        "resetExpiresAt": None,
    },
]

def setup_test_users():
    """Hash passwords and write test users to users.json"""
    users_file = Path(__file__).parent / "data" / "users.json"
    
    # Hash passwords
    for user in TEST_USERS:
        user["password"] = hash_password(user["password"])
    
    # Write to file
    with open(users_file, "w") as f:
        json.dump(TEST_USERS, f, indent=2)
    
    print(f"✅ Test users created in {users_file}")
    print("\n📝 Test Credentials:")
    print("=" * 50)
    print("ADMIN USER:")
    print("  Email: admin@test.local")
    print("  Password: admin123")
    print("\nREGULAR USER:")
    print("  Email: user@test.local")
    print("  Password: user123")
    print("=" * 50)

if __name__ == "__main__":
    setup_test_users()
