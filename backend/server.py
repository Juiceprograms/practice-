from fastapi import FastAPI, APIRouter, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import re
import jwt
from jwt.exceptions import InvalidTokenError
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Settings
JWT_SECRET = os.environ.get('JWT_SECRET', 'target-recruit-secret-key-2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI(title="Target Recruit API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# ============ UTILITY FUNCTIONS ============

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_token(user_id: str, role: str) -> str:
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    user = await db.users.find_one({"id": payload["user_id"]}, {"_id": 0, "password": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ============ MODELS ============

# Base Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class NewsletterSubscription(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    subscribed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower()

class NewsletterSubscriptionCreate(BaseModel):
    email: str
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower()

# User Models
class UserBase(BaseModel):
    email: str
    name: str
    role: str  # 'athlete' or 'coach'
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower()
    
    @field_validator('role')
    @classmethod
    def validate_role(cls, v):
        if v not in ['athlete', 'coach']:
            raise ValueError('Role must be athlete or coach')
        return v

class UserRegister(UserBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        return v

class UserLogin(BaseModel):
    email: str
    password: str

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    role: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    profile_complete: bool = False

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    profile_complete: bool
    created_at: datetime

class AuthResponse(BaseModel):
    token: str
    user: UserResponse

# Video Highlight Model
class VideoHighlight(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    url: str
    description: Optional[str] = ""
    added_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VideoHighlightCreate(BaseModel):
    title: str
    url: str
    description: Optional[str] = ""

# Athlete Profile Models
class AthleteProfileCreate(BaseModel):
    sport: str
    position: str
    high_school: str
    graduation_year: int
    gpa: float
    height: Optional[str] = ""
    weight: Optional[str] = ""
    stats: Optional[str] = ""
    bio: Optional[str] = ""
    style_of_play: Optional[str] = ""
    best_way_to_learn: Optional[str] = ""
    video_highlights: Optional[List[VideoHighlightCreate]] = []

class AthleteProfile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    sport: str
    position: str
    high_school: str
    graduation_year: int
    gpa: float
    height: Optional[str] = ""
    weight: Optional[str] = ""
    stats: Optional[str] = ""
    bio: Optional[str] = ""
    style_of_play: Optional[str] = ""
    best_way_to_learn: Optional[str] = ""
    video_highlights: List[VideoHighlight] = []
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AthleteProfileResponse(AthleteProfile):
    user_name: Optional[str] = ""
    user_email: Optional[str] = ""

# Coach Profile Models
class CoachProfileCreate(BaseModel):
    college: str
    sport: str
    program_level: str  # D1, D2, D3, NAIA, JUCO
    title: Optional[str] = ""
    contact_phone: Optional[str] = ""
    program_description: Optional[str] = ""
    style_of_play: Optional[str] = ""
    style_of_coaching: Optional[str] = ""
    
    @field_validator('program_level')
    @classmethod
    def validate_program_level(cls, v):
        valid_levels = ['D1', 'D2', 'D3', 'NAIA', 'JUCO']
        if v not in valid_levels:
            raise ValueError(f'Program level must be one of: {", ".join(valid_levels)}')
        return v

class CoachProfile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    college: str
    sport: str
    program_level: str
    title: Optional[str] = ""
    contact_phone: Optional[str] = ""
    program_description: Optional[str] = ""
    style_of_play: Optional[str] = ""
    style_of_coaching: Optional[str] = ""
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CoachProfileResponse(CoachProfile):
    user_name: Optional[str] = ""
    user_email: Optional[str] = ""

# Message Models
class MessageCreate(BaseModel):
    recipient_id: str
    content: str

class Message(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str
    recipient_id: str
    content: str
    read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MessageResponse(BaseModel):
    id: str
    sender_id: str
    sender_name: str
    sender_role: str
    recipient_id: str
    recipient_name: str
    content: str
    read: bool
    created_at: datetime

class ConversationResponse(BaseModel):
    user_id: str
    user_name: str
    user_role: str
    last_message: str
    last_message_time: datetime
    unread_count: int


# ============ ROUTES ============

# Root
@api_router.get("/")
async def root():
    return {"message": "Target Recruit API"}

# Status Check Routes
@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_obj = StatusCheck(**input.model_dump())
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    return status_checks

# Newsletter Routes
@api_router.post("/newsletter", response_model=NewsletterSubscription)
async def subscribe_newsletter(input: NewsletterSubscriptionCreate):
    existing = await db.newsletter_subscriptions.find_one({"email": input.email.lower()}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already subscribed")
    subscription = NewsletterSubscription(email=input.email)
    doc = subscription.model_dump()
    doc['subscribed_at'] = doc['subscribed_at'].isoformat()
    await db.newsletter_subscriptions.insert_one(doc)
    return subscription

@api_router.get("/newsletter", response_model=List[NewsletterSubscription])
async def get_newsletter_subscriptions():
    subscriptions = await db.newsletter_subscriptions.find({}, {"_id": 0}).to_list(1000)
    for sub in subscriptions:
        if isinstance(sub['subscribed_at'], str):
            sub['subscribed_at'] = datetime.fromisoformat(sub['subscribed_at'])
    return subscriptions


# ============ AUTH ROUTES ============

@api_router.post("/auth/register", response_model=AuthResponse)
async def register(input: UserRegister):
    # Check if email exists
    existing = await db.users.find_one({"email": input.email.lower()}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        email=input.email.lower(),
        name=input.name,
        role=input.role
    )
    
    # Store user with hashed password
    doc = user.model_dump()
    doc['password'] = hash_password(input.password)
    doc['created_at'] = doc['created_at'].isoformat()
    await db.users.insert_one(doc)
    
    # Create token
    token = create_token(user.id, user.role)
    
    return AuthResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            profile_complete=user.profile_complete,
            created_at=user.created_at
        )
    )

@api_router.post("/auth/login", response_model=AuthResponse)
async def login(input: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": input.email.lower()}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not verify_password(input.password, user_doc['password']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Check profile completion
    profile_complete = False
    if user_doc['role'] == 'athlete':
        profile = await db.athlete_profiles.find_one({"user_id": user_doc['id']}, {"_id": 0})
        profile_complete = profile is not None
    else:
        profile = await db.coach_profiles.find_one({"user_id": user_doc['id']}, {"_id": 0})
        profile_complete = profile is not None
    
    # Create token
    token = create_token(user_doc['id'], user_doc['role'])
    
    created_at = user_doc['created_at']
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return AuthResponse(
        token=token,
        user=UserResponse(
            id=user_doc['id'],
            email=user_doc['email'],
            name=user_doc['name'],
            role=user_doc['role'],
            profile_complete=profile_complete,
            created_at=created_at
        )
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    # Check profile completion
    profile_complete = False
    if current_user['role'] == 'athlete':
        profile = await db.athlete_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
        profile_complete = profile is not None
    else:
        profile = await db.coach_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
        profile_complete = profile is not None
    
    created_at = current_user['created_at']
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return UserResponse(
        id=current_user['id'],
        email=current_user['email'],
        name=current_user['name'],
        role=current_user['role'],
        profile_complete=profile_complete,
        created_at=created_at
    )


# ============ ATHLETE PROFILE ROUTES ============

@api_router.post("/athlete/profile", response_model=AthleteProfile)
async def create_athlete_profile(input: AthleteProfileCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can create athlete profiles")
    
    # Check if profile exists
    existing = await db.athlete_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists. Use PUT to update.")
    
    # Convert video highlights
    video_highlights = [
        VideoHighlight(title=v.title, url=v.url, description=v.description)
        for v in (input.video_highlights or [])
    ]
    
    profile = AthleteProfile(
        user_id=current_user['id'],
        sport=input.sport,
        position=input.position,
        high_school=input.high_school,
        graduation_year=input.graduation_year,
        gpa=input.gpa,
        height=input.height,
        weight=input.weight,
        stats=input.stats,
        bio=input.bio,
        style_of_play=input.style_of_play,
        best_way_to_learn=input.best_way_to_learn,
        video_highlights=video_highlights
    )
    
    doc = profile.model_dump()
    doc['updated_at'] = doc['updated_at'].isoformat()
    for vh in doc['video_highlights']:
        vh['added_at'] = vh['added_at'].isoformat()
    
    await db.athlete_profiles.insert_one(doc)
    
    # Update user profile_complete status
    await db.users.update_one({"id": current_user['id']}, {"$set": {"profile_complete": True}})
    
    return profile

@api_router.put("/athlete/profile", response_model=AthleteProfile)
async def update_athlete_profile(input: AthleteProfileCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can update athlete profiles")
    
    # Convert video highlights
    video_highlights = [
        VideoHighlight(title=v.title, url=v.url, description=v.description)
        for v in (input.video_highlights or [])
    ]
    
    profile = AthleteProfile(
        user_id=current_user['id'],
        sport=input.sport,
        position=input.position,
        high_school=input.high_school,
        graduation_year=input.graduation_year,
        gpa=input.gpa,
        height=input.height,
        weight=input.weight,
        stats=input.stats,
        bio=input.bio,
        style_of_play=input.style_of_play,
        best_way_to_learn=input.best_way_to_learn,
        video_highlights=video_highlights
    )
    
    doc = profile.model_dump()
    doc['updated_at'] = doc['updated_at'].isoformat()
    for vh in doc['video_highlights']:
        vh['added_at'] = vh['added_at'].isoformat()
    
    result = await db.athlete_profiles.replace_one({"user_id": current_user['id']}, doc, upsert=True)
    
    return profile

@api_router.get("/athlete/profile", response_model=AthleteProfileResponse)
async def get_my_athlete_profile(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can view athlete profiles")
    
    profile = await db.athlete_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if isinstance(profile['updated_at'], str):
        profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
    for vh in profile.get('video_highlights', []):
        if isinstance(vh.get('added_at'), str):
            vh['added_at'] = datetime.fromisoformat(vh['added_at'])
    
    profile['user_name'] = current_user['name']
    profile['user_email'] = current_user['email']
    
    return AthleteProfileResponse(**profile)

@api_router.get("/athlete/profile/{user_id}", response_model=AthleteProfileResponse)
async def get_athlete_profile(user_id: str, current_user: dict = Depends(get_current_user)):
    profile = await db.athlete_profiles.find_one({"user_id": user_id}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    user = await db.users.find_one({"id": user_id}, {"_id": 0, "password": 0})
    
    if isinstance(profile['updated_at'], str):
        profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
    for vh in profile.get('video_highlights', []):
        if isinstance(vh.get('added_at'), str):
            vh['added_at'] = datetime.fromisoformat(vh['added_at'])
    
    profile['user_name'] = user['name'] if user else ""
    profile['user_email'] = user['email'] if user else ""
    
    return AthleteProfileResponse(**profile)

@api_router.post("/athlete/profile/video", response_model=AthleteProfile)
async def add_video_highlight(input: VideoHighlightCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can add video highlights")
    
    video = VideoHighlight(title=input.title, url=input.url, description=input.description)
    video_doc = video.model_dump()
    video_doc['added_at'] = video_doc['added_at'].isoformat()
    
    result = await db.athlete_profiles.update_one(
        {"user_id": current_user['id']},
        {"$push": {"video_highlights": video_doc}, "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    profile = await db.athlete_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
    if isinstance(profile['updated_at'], str):
        profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
    for vh in profile.get('video_highlights', []):
        if isinstance(vh.get('added_at'), str):
            vh['added_at'] = datetime.fromisoformat(vh['added_at'])
    
    return AthleteProfile(**profile)

@api_router.delete("/athlete/profile/video/{video_id}")
async def delete_video_highlight(video_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can delete video highlights")
    
    result = await db.athlete_profiles.update_one(
        {"user_id": current_user['id']},
        {"$pull": {"video_highlights": {"id": video_id}}, "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return {"message": "Video highlight deleted"}


# ============ COACH PROFILE ROUTES ============

@api_router.post("/coach/profile", response_model=CoachProfile)
async def create_coach_profile(input: CoachProfileCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'coach':
        raise HTTPException(status_code=403, detail="Only coaches can create coach profiles")
    
    existing = await db.coach_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists. Use PUT to update.")
    
    profile = CoachProfile(
        user_id=current_user['id'],
        **input.model_dump()
    )
    
    doc = profile.model_dump()
    doc['updated_at'] = doc['updated_at'].isoformat()
    
    await db.coach_profiles.insert_one(doc)
    await db.users.update_one({"id": current_user['id']}, {"$set": {"profile_complete": True}})
    
    return profile

@api_router.put("/coach/profile", response_model=CoachProfile)
async def update_coach_profile(input: CoachProfileCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'coach':
        raise HTTPException(status_code=403, detail="Only coaches can update coach profiles")
    
    profile = CoachProfile(
        user_id=current_user['id'],
        **input.model_dump()
    )
    
    doc = profile.model_dump()
    doc['updated_at'] = doc['updated_at'].isoformat()
    
    await db.coach_profiles.replace_one({"user_id": current_user['id']}, doc, upsert=True)
    
    return profile

@api_router.get("/coach/profile", response_model=CoachProfileResponse)
async def get_my_coach_profile(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'coach':
        raise HTTPException(status_code=403, detail="Only coaches can view coach profiles")
    
    profile = await db.coach_profiles.find_one({"user_id": current_user['id']}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if isinstance(profile['updated_at'], str):
        profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
    
    profile['user_name'] = current_user['name']
    profile['user_email'] = current_user['email']
    
    return CoachProfileResponse(**profile)

@api_router.get("/coach/profile/{user_id}", response_model=CoachProfileResponse)
async def get_coach_profile(user_id: str, current_user: dict = Depends(get_current_user)):
    profile = await db.coach_profiles.find_one({"user_id": user_id}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    user = await db.users.find_one({"id": user_id}, {"_id": 0, "password": 0})
    
    if isinstance(profile['updated_at'], str):
        profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
    
    profile['user_name'] = user['name'] if user else ""
    profile['user_email'] = user['email'] if user else ""
    
    return CoachProfileResponse(**profile)


# ============ SEARCH ROUTES ============

@api_router.get("/search/athletes", response_model=List[AthleteProfileResponse])
async def search_athletes(
    sport: Optional[str] = None,
    position: Optional[str] = None,
    graduation_year: Optional[int] = None,
    min_gpa: Optional[float] = None,
    program_level: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    if sport:
        query["sport"] = {"$regex": sport, "$options": "i"}
    if position:
        query["position"] = {"$regex": position, "$options": "i"}
    if graduation_year:
        query["graduation_year"] = graduation_year
    if min_gpa:
        query["gpa"] = {"$gte": min_gpa}
    
    profiles = await db.athlete_profiles.find(query, {"_id": 0}).to_list(100)
    
    result = []
    for profile in profiles:
        user = await db.users.find_one({"id": profile['user_id']}, {"_id": 0, "password": 0})
        if isinstance(profile['updated_at'], str):
            profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
        for vh in profile.get('video_highlights', []):
            if isinstance(vh.get('added_at'), str):
                vh['added_at'] = datetime.fromisoformat(vh['added_at'])
        profile['user_name'] = user['name'] if user else ""
        profile['user_email'] = user['email'] if user else ""
        result.append(AthleteProfileResponse(**profile))
    
    return result

@api_router.get("/search/coaches", response_model=List[CoachProfileResponse])
async def search_coaches(
    sport: Optional[str] = None,
    program_level: Optional[str] = None,
    college: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    if sport:
        query["sport"] = {"$regex": sport, "$options": "i"}
    if program_level:
        query["program_level"] = program_level
    if college:
        query["college"] = {"$regex": college, "$options": "i"}
    
    profiles = await db.coach_profiles.find(query, {"_id": 0}).to_list(100)
    
    result = []
    for profile in profiles:
        user = await db.users.find_one({"id": profile['user_id']}, {"_id": 0, "password": 0})
        if isinstance(profile['updated_at'], str):
            profile['updated_at'] = datetime.fromisoformat(profile['updated_at'])
        profile['user_name'] = user['name'] if user else ""
        profile['user_email'] = user['email'] if user else ""
        result.append(CoachProfileResponse(**profile))
    
    return result


# ============ MESSAGING ROUTES ============

@api_router.post("/messages", response_model=MessageResponse)
async def send_message(input: MessageCreate, current_user: dict = Depends(get_current_user)):
    # Verify recipient exists
    recipient = await db.users.find_one({"id": input.recipient_id}, {"_id": 0, "password": 0})
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")
    
    message = Message(
        sender_id=current_user['id'],
        recipient_id=input.recipient_id,
        content=input.content
    )
    
    doc = message.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.messages.insert_one(doc)
    
    return MessageResponse(
        id=message.id,
        sender_id=message.sender_id,
        sender_name=current_user['name'],
        sender_role=current_user['role'],
        recipient_id=message.recipient_id,
        recipient_name=recipient['name'],
        content=message.content,
        read=message.read,
        created_at=message.created_at
    )

@api_router.get("/messages/conversations", response_model=List[ConversationResponse])
async def get_conversations(current_user: dict = Depends(get_current_user)):
    user_id = current_user['id']
    
    # Get all messages involving the user
    messages = await db.messages.find(
        {"$or": [{"sender_id": user_id}, {"recipient_id": user_id}]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(1000)
    
    # Group by conversation partner
    conversations = {}
    for msg in messages:
        partner_id = msg['recipient_id'] if msg['sender_id'] == user_id else msg['sender_id']
        
        if partner_id not in conversations:
            partner = await db.users.find_one({"id": partner_id}, {"_id": 0, "password": 0})
            if not partner:
                continue
            
            created_at = msg['created_at']
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            
            conversations[partner_id] = {
                "user_id": partner_id,
                "user_name": partner['name'],
                "user_role": partner['role'],
                "last_message": msg['content'],
                "last_message_time": created_at,
                "unread_count": 0
            }
        
        # Count unread messages
        if msg['recipient_id'] == user_id and not msg['read']:
            conversations[partner_id]['unread_count'] += 1
    
    return [ConversationResponse(**conv) for conv in conversations.values()]

@api_router.get("/messages/{user_id}", response_model=List[MessageResponse])
async def get_messages_with_user(user_id: str, current_user: dict = Depends(get_current_user)):
    current_id = current_user['id']
    
    # Get other user info
    other_user = await db.users.find_one({"id": user_id}, {"_id": 0, "password": 0})
    if not other_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get messages between users
    messages = await db.messages.find(
        {"$or": [
            {"sender_id": current_id, "recipient_id": user_id},
            {"sender_id": user_id, "recipient_id": current_id}
        ]},
        {"_id": 0}
    ).sort("created_at", 1).to_list(1000)
    
    # Mark messages as read
    await db.messages.update_many(
        {"sender_id": user_id, "recipient_id": current_id, "read": False},
        {"$set": {"read": True}}
    )
    
    result = []
    for msg in messages:
        is_sender = msg['sender_id'] == current_id
        sender = current_user if is_sender else other_user
        recipient = other_user if is_sender else current_user
        
        created_at = msg['created_at']
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        result.append(MessageResponse(
            id=msg['id'],
            sender_id=msg['sender_id'],
            sender_name=sender['name'],
            sender_role=sender['role'],
            recipient_id=msg['recipient_id'],
            recipient_name=recipient['name'],
            content=msg['content'],
            read=msg['read'],
            created_at=created_at
        ))
    
    return result


# ============ ANALYTICS ROUTES ============

@api_router.get("/analytics/dashboard")
async def get_dashboard_analytics(current_user: dict = Depends(get_current_user)):
    user_id = current_user['id']
    role = current_user['role']
    
    # Get message stats
    total_messages = await db.messages.count_documents(
        {"$or": [{"sender_id": user_id}, {"recipient_id": user_id}]}
    )
    unread_messages = await db.messages.count_documents(
        {"recipient_id": user_id, "read": False}
    )
    
    # Get unique conversations
    sent = await db.messages.distinct("recipient_id", {"sender_id": user_id})
    received = await db.messages.distinct("sender_id", {"recipient_id": user_id})
    unique_connections = len(set(sent + received))
    
    # Role-specific stats
    if role == 'athlete':
        # How many coaches have messaged this athlete
        interested_coaches = len(received)
        profile = await db.athlete_profiles.find_one({"user_id": user_id}, {"_id": 0})
        profile_views = 0  # Would need view tracking
        
        return {
            "total_messages": total_messages,
            "unread_messages": unread_messages,
            "unique_connections": unique_connections,
            "interested_coaches": interested_coaches,
            "profile_views": profile_views,
            "profile_complete": profile is not None
        }
    else:
        # How many athletes this coach has contacted
        athletes_contacted = len(sent)
        total_athletes = await db.athlete_profiles.count_documents({})
        
        return {
            "total_messages": total_messages,
            "unread_messages": unread_messages,
            "unique_connections": unique_connections,
            "athletes_contacted": athletes_contacted,
            "total_athletes_available": total_athletes
        }



# ============ BROWSE PROGRAMS ============

@api_router.get("/programs/browse")
async def browse_programs(current_user: dict = Depends(get_current_user)):
    """Get all school placeholder programs for browsing"""
    # Only allow athletes to browse
    if current_user['role'] != 'athlete':
        raise HTTPException(status_code=403, detail="Only athletes can browse programs")
    
    # Get all school placeholder coach profiles with user info
    school_users = await db.users.find(
        {"is_school_placeholder": True, "role": "coach"},
        {"_id": 0}
    ).to_list(100)
    
    programs = []
    for school_user in school_users:
        # Get the coach profile
        profile = await db.coach_profiles.find_one(
            {"user_id": school_user['id']},
            {"_id": 0}
        )
        
        if profile:
            # Combine user and profile data
            program_data = {
                "user_id": school_user['id'],
                "coach_name": school_user['name'],
                "email": school_user['email'],
                "college": profile.get('college', ''),
                "sport": profile.get('sport', ''),
                "program_level": profile.get('program_level', ''),
                "title": profile.get('title', ''),
                "contact_phone": profile.get('contact_phone', ''),
                "style_of_play": profile.get('style_of_play', ''),
                "style_of_coaching": profile.get('style_of_coaching', ''),
                "program_description": profile.get('program_description', ''),
                "division": profile.get('division', ''),
                "conference": profile.get('conference', ''),
                "location": profile.get('location', ''),
                "gpa_requirement": profile.get('gpa_requirement', '')
            }
            programs.append(program_data)
    
    return programs


# ============ APP CONFIGURATION ============

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
