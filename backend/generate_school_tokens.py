#!/usr/bin/env python3
"""
Admin Token Generator for School Accounts
Generates JWT tokens for school accounts for testing/admin access
"""
import asyncio
import os
import jwt
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from pathlib import Path

# Load environment
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# JWT Settings (match server.py)
JWT_SECRET = os.environ.get('JWT_SECRET', 'target-recruit-secret-key-2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

def create_token(user_id: str, role: str) -> str:
    """Create JWT token for a user"""
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def generate_tokens():
    """Generate tokens for all school accounts"""
    # Connect to MongoDB
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'test_database')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 60)
    print("ADMIN TOKEN GENERATOR - School Accounts")
    print("=" * 60)
    print(f"Database: {db_name}")
    print(f"Token expiration: {JWT_EXPIRATION_HOURS} hours\n")
    
    # Get all school accounts
    school_accounts = await db.users.find(
        {"is_school_placeholder": True},
        {"_id": 0}
    ).to_list(100)
    
    if not school_accounts:
        print("❌ No school accounts found!")
        client.close()
        return
    
    print(f"Found {len(school_accounts)} school accounts\n")
    
    tokens = []
    for account in school_accounts:
        user_id = account.get('id')
        email = account.get('email')
        name = account.get('name')
        role = account.get('role')
        
        # Generate token
        token = create_token(user_id, role)
        
        tokens.append({
            'name': name,
            'email': email,
            'token': token
        })
        
        print(f"🏀 {name}")
        print(f"   Email: {email}")
        print(f"   Token: {token}")
        print()
    
    # Save to file
    output_file = ROOT_DIR / 'school_tokens.txt'
    with open(output_file, 'w') as f:
        f.write("SCHOOL ACCOUNT TOKENS\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n")
        f.write(f"Expires in: {JWT_EXPIRATION_HOURS} hours\n\n")
        
        for token_data in tokens:
            f.write(f"School: {token_data['name']}\n")
            f.write(f"Email: {token_data['email']}\n")
            f.write(f"Token: {token_data['token']}\n\n")
    
    print("=" * 60)
    print(f"✅ Tokens saved to: {output_file}")
    print("=" * 60)
    print("\nUsage:")
    print("1. Copy a token from the file")
    print("2. In browser console, run: localStorage.setItem('token', 'YOUR_TOKEN_HERE')")
    print("3. Refresh the page")
    print("4. You'll be logged in as that school!\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(generate_tokens())
