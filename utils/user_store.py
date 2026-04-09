import json
import os
from filelock import FileLock
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

def ensure_data_files():
    """Ensure data directory and files exist"""
    os.makedirs(DATA_DIR, exist_ok=True)

    filepath = os.path.join(DATA_DIR, 'users.json')
    if not os.path.exists(filepath):
        with open(filepath, 'w') as f:
            json.dump([], f)

def read_json_file(filename: str) -> List[Dict[str, Any]]:
    """Read data from JSON file with file locking"""
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, filename)
    lock_path = f"{filepath}.lock"
    
    with FileLock(lock_path, timeout=10):
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            return json.load(f)

def write_json_file(filename: str, data: List[Dict[str, Any]]):
    """Write data to JSON file with file locking"""
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, filename)
    lock_path = f"{filepath}.lock"
    
    with FileLock(lock_path, timeout=10):
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

def find_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Find user by email"""
    users = read_json_file('users.json')
    return next((u for u in users if u['email'] == email), None)

def find_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Find user by ID"""
    users = read_json_file('users.json')
    return next((u for u in users if u['id'] == user_id), None)

def update_user(user_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Update user and return updated user"""
    users = read_json_file('users.json')
    for i, user in enumerate(users):
        if user['id'] == user_id:
            users[i].update(updates)
            users[i]['updatedAt'] = datetime.now(timezone.utc).isoformat()
            write_json_file('users.json', users)
            return users[i]
    return None

def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create new user"""
    users = read_json_file('users.json')
    user_data['createdAt'] = datetime.now(timezone.utc).isoformat()
    user_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    users.append(user_data)
    write_json_file('users.json', users)
    return user_data
