from werkzeug.security import generate_password_hash, check_password_hash
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import os
import uuid
import datetime
import ssl
import sys

# Lazy MongoDB connection - no global connections established at import time
_client = None
_db = None
_users_collection = None
_reminders_collection = None

def get_client():
    global _client
    if _client is None:
        from pymongo.errors import ConfigurationError, ConnectionFailure
        import ssl
        import certifi

        from urllib.parse import quote_plus

        MONGO_URI = os.environ.get("MONGO_URI") or "mongodb+srv://Vishal:KNE3nssN53RzAG58@cluster0.fc7cyys.mongodb.net/reminder_app?appName=Cluster0"
        if not MONGO_URI:
            raise ValueError("MONGO_URI environment variable is not set. Please set it to your MongoDB connection string.")

        try:
            if MONGO_URI.startswith("mongodb+srv://"):
                # Atlas connection - optimized for serverless
                _client = MongoClient(
                    MONGO_URI,
                    tls=True,
                    tlsCAFile=certifi.where(),
                    connectTimeoutMS=15000,  # Reduced for serverless
                    socketTimeoutMS=15000,   # Reduced for serverless
                    maxPoolSize=1,           # Single connection for serverless
                    maxIdleTimeMS=30000,     # Close idle connections quickly
                    retryWrites=True,
                    retryReads=True
                )
            else:
                # Local connection
                _client = MongoClient(
                    MONGO_URI,
                    connectTimeoutMS=30000,
                    socketTimeoutMS=30000,
                    maxPoolSize=1,
                )

            # Test the connection
            _client.admin.command("ping")
            print("✅ MongoDB connection established.")

        except (ConfigurationError, ConnectionFailure) as e:
            print(f"❌ MongoDB connection failed: {e}")
            raise e

    return _client

def get_db():
    global _db
    if _db is None:
        _db = get_client()['reminder_app']
    return _db

def get_users_collection():
    global _users_collection
    if _users_collection is None:
        _users_collection = get_db()['users']
    return _users_collection

def get_reminders_collection():
    global _reminders_collection
    if _reminders_collection is None:
        _reminders_collection = get_db()['reminders']
    return _reminders_collection

# Remove global assignments to prevent connection at import time

def read_users():
    return list(get_users_collection().find())

def write_users(users):
    # This function is not needed in MongoDB, but kept for compatibility
    pass

def add_user(email, password):
    if get_users_collection().find_one({'email': email}):
        return None
    user_id = str(uuid.uuid4())
    password_hash = generate_password_hash(password)
    new_user = {
        'id': user_id,
        'email': email,
        'password_hash': password_hash,
        'is_email_confirmed': False,  # Now requires OTP verification
        'verification_token': '',
        'reset_token': '',
        'reset_token_expiry': '',
        'profile_picture': '',
        'bio': '',
        'email_credentials': '',
        'app_password': '',
        # OTP fields
        'otp_code': '',
        'otp_expiry': '',
        'otp_attempts': 0,
        'is_verified': False
    }
    get_users_collection().insert_one(new_user)
    return user_id

def get_user_by_email(email):
    return get_users_collection().find_one({'email': email})

def get_user_by_id(user_id):
    return get_users_collection().find_one({'id': user_id})

def update_user_password(user_id, new_password_hash):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'password_hash': new_password_hash}}
    )
    return result.modified_count > 0

def update_user_profile_picture(user_id, filename):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'profile_picture': filename}}
    )
    return result.modified_count > 0

def update_user_bio(user_id, bio):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'bio': bio}}
    )
    return result.modified_count > 0

def update_user_email_credentials(user_id, email, app_password):
    print(f"DEBUG: update_user_email_credentials called with user_id: {user_id}, email: {email}, app_password: {app_password}", file=sys.stderr)
    try:
        result = get_users_collection().update_one(
            {'id': user_id},
            {'$set': {'email_credentials': email, 'app_password': app_password}}
        )
        print(f"DEBUG: MongoDB update result: {result}, matched_count: {result.matched_count}", file=sys.stderr)
        return result.matched_count > 0
    except Exception as e:
        print(f"DEBUG: Exception in update_user_email_credentials: {e}", file=sys.stderr)
        return False

def update_user_reminder_email(user_id, email):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'reminder_email': email}}
    )
    return result.modified_count > 0

def update_user_reminder_app_password(user_id, app_password):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'reminder_app_password': app_password}}
    )
    return result.modified_count > 0

def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)

# Stub functions for removed email verification features
def generate_verification_token(email):
    return str(uuid.uuid4())

def set_verification_token(user_id, token):
    pass

def verify_email(token):
    return True

def generate_reset_token(email):
    return str(uuid.uuid4())

def set_reset_token(user_id, token, expiry):
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {'reset_token': token, 'reset_token_expiry': str(expiry)}}
    )
    return result.modified_count > 0

def reset_password(token, new_password):
    result = get_users_collection().update_one(
        {'reset_token': token},
        {'$set': {'password_hash': generate_password_hash(new_password), 'reset_token': '', 'reset_token_expiry': ''}}
    )
    return result.modified_count > 0

# Reminder functions
def get_all_reminders():
    return list(get_reminders_collection().find())

def mark_reminder_completed(reminder_id, completed=True):
    result = get_reminders_collection().update_one(
        {'id': str(reminder_id)},
        {'$set': {'is_completed': completed}}
    )
    return result.modified_count > 0

def add_reminder(user_id, title, description, reminder_time, recipient_email):
    reminder_id = str(uuid.uuid4())
    new_reminder = {
        'id': reminder_id,
        'user_id': user_id,
        'title': title,
        'description': description,
        'reminder_time': reminder_time.strftime('%Y-%m-%d %H:%M:%S'),
        'recipient_email': recipient_email,
        'is_completed': False
    }
    get_reminders_collection().insert_one(new_reminder)
    return reminder_id

def get_reminders_by_user_id(user_id):
    return list(get_reminders_collection().find({'user_id': user_id}))

def get_reminder_by_id(reminder_id):
    return get_reminders_collection().find_one({'id': reminder_id})

def update_reminder(reminder_id, title=None, description=None, reminder_time=None, recipient_email=None, is_completed=None):
    update_fields = {}
    if title is not None:
        update_fields['title'] = title
    if description is not None:
        update_fields['description'] = description
    if reminder_time is not None:
        update_fields['reminder_time'] = reminder_time.strftime('%Y-%m-%d %H:%M:%S')
    if recipient_email is not None:
        update_fields['recipient_email'] = recipient_email
    if is_completed is not None:
        update_fields['is_completed'] = is_completed

    if update_fields:
        result = get_reminders_collection().update_one(
            {'id': reminder_id},
            {'$set': update_fields}
        )
        return result.matched_count > 0
    return False

def delete_reminder(reminder_id):
    result = get_reminders_collection().delete_one({'id': reminder_id})
    return result.deleted_count > 0

def delete_all_reminders_by_user(user_id):
    # Soft delete all reminders by marking them as deleted
    result = get_reminders_collection().update_many(
        {'user_id': user_id, 'is_deleted': {'$ne': True}},
        {'$set': {'is_deleted': True, 'deleted_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}}
    )
    return result.modified_count

def soft_delete_reminder(reminder_id):
    result = get_reminders_collection().update_one(
        {'id': reminder_id},
        {'$set': {'is_deleted': True, 'deleted_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}}
    )
    return result.modified_count > 0

def restore_reminder(reminder_id):
    result = get_reminders_collection().update_one(
        {'id': reminder_id},
        {'$unset': {'is_deleted': '', 'deleted_at': ''}}
    )
    return result.modified_count > 0

def get_deleted_reminders_by_user(user_id):
    return list(get_reminders_collection().find({'user_id': user_id, 'is_deleted': True}))

def permanently_delete_reminder(reminder_id):
    result = get_reminders_collection().delete_one({'id': reminder_id})
    return result.deleted_count > 0

def permanently_delete_all_deleted_reminders(user_id):
    result = get_reminders_collection().delete_many({'user_id': user_id, 'is_deleted': True})
    return result.deleted_count

# OTP functions
import secrets
from datetime import datetime, timedelta

def generate_otp():
    """Generate a secure 6-digit OTP code"""
    return str(secrets.randbelow(900000) + 100000)

def set_otp(user_id, otp_code):
    """Store OTP with expiry (10 minutes)"""
    expiry = datetime.now() + timedelta(minutes=10)
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$set': {
            'otp_code': otp_code,
            'otp_expiry': expiry.isoformat(),
            'otp_attempts': 0
        }}
    )
    return result.modified_count > 0

def verify_otp(user_id, otp_code):
    """Verify OTP with attempt tracking (max 3 attempts)"""
    user_data = get_users_collection().find_one({'id': user_id})
    if not user_data:
        return False, "User not found"

    # Check if OTP exists and is not expired
    if not user_data.get('otp_code') or not user_data.get('otp_expiry'):
        return False, "No OTP found"

    # Check expiry
    expiry = datetime.fromisoformat(user_data['otp_expiry'])
    if datetime.now() > expiry:
        clear_otp(user_id)  # Clean up expired OTP
        return False, "OTP expired"

    # Check attempts
    attempts = user_data.get('otp_attempts', 0)
    if attempts >= 3:
        clear_otp(user_id)  # Clean up after max attempts
        return False, "Too many failed attempts"

    # Verify OTP
    if user_data['otp_code'] == otp_code:
        # Success - clear OTP and mark as verified
        clear_otp(user_id)
        get_users_collection().update_one(
            {'id': user_id},
            {'$set': {'is_verified': True}}
        )
        return True, "OTP verified successfully"
    else:
        # Failed - increment attempts
        get_users_collection().update_one(
            {'id': user_id},
            {'$inc': {'otp_attempts': 1}}
        )
        remaining_attempts = 2 - attempts
        return False, f"Invalid OTP. {remaining_attempts} attempts remaining"

def clear_otp(user_id):
    """Remove OTP after successful verification or cleanup"""
    result = get_users_collection().update_one(
        {'id': user_id},
        {'$unset': {
            'otp_code': '',
            'otp_expiry': '',
            'otp_attempts': ''
        }}
    )
    return result.modified_count > 0

def get_otp_status(user_id):
    """Return OTP status and resend eligibility"""
    user_data = get_users_collection().find_one({'id': user_id})
    if not user_data:
        return {'can_resend': False, 'message': 'User not found'}

    otp_code = user_data.get('otp_code')
    otp_expiry = user_data.get('otp_expiry')

    if not otp_code or not otp_expiry:
        return {'can_resend': True, 'message': 'No active OTP'}

    expiry = datetime.fromisoformat(otp_expiry)
    now = datetime.now()

    if now > expiry:
        clear_otp(user_id)
        return {'can_resend': True, 'message': 'OTP expired'}

    # Check if can resend (at least 1 minute since last OTP)
    # For simplicity, allow resend if OTP exists and is not expired
    time_remaining = expiry - now
    minutes_remaining = int(time_remaining.total_seconds() / 60)

    return {
        'can_resend': False,  # Don't allow resend while active OTP exists
        'message': f'OTP active. Expires in {minutes_remaining} minutes',
        'expires_in_minutes': minutes_remaining
    }
