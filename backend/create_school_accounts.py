#!/usr/bin/env python3
"""
Script to create pre-populated school coach accounts
These accounts are placeholders until schools claim them
"""
import asyncio
import os
from uuid import uuid4
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime, timezone

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Schools data
SCHOOLS = [
    {
        "name": "Claflin University",
        "email": "claflin@targetrecruit.system",
        "sport": "Basketball",
        "division": "D2",
        "conference": "SIAC",
        "location": "Orangeburg, SC",
        "gpa_requirement": "2.8–3.0",
        "coach_name": "Coach Marcus Reed",
        "coaching_style": "Player-development focused, discipline-first approach with emphasis on fundamentals and accountability.",
        "teaching_style": "Hands-on instruction combined with extensive film study. Focus on individual skill development and understanding game situations through video breakdown.",
        "program_description": "Competitive D2 SIAC program focused on balanced offensive schemes and strong half-court defensive principles. Playstyle: Balanced offense with structured sets, strong half-court defense, emphasis on team basketball. GPA Requirement: 2.8–3.0. Location: Orangeburg, SC.",
        "title": "Head Coach",
        "program_level": "D2"
    },
    {
        "name": "Benedict College",
        "email": "benedict@targetrecruit.system",
        "sport": "Basketball",
        "division": "D2",
        "conference": "SIAC",
        "location": "Columbia, SC",
        "gpa_requirement": "2.0+",
        "coach_name": "Coach Jamal Carter",
        "coaching_style": "High-energy, motivation-driven approach that emphasizes player confidence and competitive spirit. Creates an electric atmosphere that pushes players to exceed their limits.",
        "teaching_style": "Heavy emphasis on repetition and conditioning. Players learn through consistent practice and physical preparation. Focus on building muscle memory and endurance.",
        "program_description": "Exciting D2 SIAC program known for up-tempo basketball and aggressive defensive pressure. Playstyle: Fast-paced transition offense, full-court press defense, high-energy system. GPA Requirement: 2.0+. Location: Columbia, SC.",
        "title": "Head Coach",
        "program_level": "D2"
    },
    {
        "name": "Allen University",
        "email": "allen@targetrecruit.system",
        "sport": "Basketball",
        "division": "D2",
        "conference": "SIAC",
        "location": "Columbia, SC",
        "gpa_requirement": "2.5+",
        "coach_name": "Coach Andre Wilson",
        "coaching_style": "Fundamentals-first, structured approach with clear expectations and systematic development. Values discipline and proper technique in every aspect of the game.",
        "teaching_style": "Drill-based instruction with strong positional focus. Players learn through repetitive skill work and position-specific training. Emphasis on mastering the basics.",
        "program_description": "Structured D2 SIAC program built on sound fundamentals and half-court execution. Playstyle: Half-court offensive sets, pick-and-roll heavy system, emphasis on execution and fundamentals. GPA Requirement: 2.5+. Location: Columbia, SC.",
        "title": "Head Coach",
        "program_level": "D2"
    },
    {
        "name": "Clark Atlanta University",
        "email": "clarkatlanta@targetrecruit.system",
        "sport": "Basketball",
        "division": "D2",
        "conference": "SIAC",
        "location": "Atlanta, GA",
        "gpa_requirement": "3.0",
        "coach_name": "Coach Derrick Johnson",
        "coaching_style": "Player empowerment approach that encourages offensive creativity and individual expression within team concepts. Values player input and adaptability.",
        "teaching_style": "Film study combined with situational learning. Players learn to read and react through game simulation and video analysis. Focus on basketball IQ development.",
        "program_description": "Dynamic D2 SIAC program in Atlanta featuring guard-oriented offense and perimeter shooting. Playstyle: Guard-heavy scoring system, perimeter shooting emphasis, creative offensive schemes. GPA Requirement: 3.0. Location: Atlanta, GA.",
        "title": "Head Coach",
        "program_level": "D2"
    },
    {
        "name": "University of South Carolina",
        "email": "southcarolina@targetrecruit.system",
        "sport": "Basketball",
        "division": "D1",
        "conference": "SEC",
        "location": "Columbia, SC",
        "gpa_requirement": "3.5–4.0",
        "coach_name": "Coach Brian Thompson",
        "coaching_style": "Competitive, defense-first mentality with high standards and expectations. Demands excellence in all areas and holds players accountable to elite standards.",
        "teaching_style": "High accountability combined with detailed film breakdowns. Players are expected to understand assignments thoroughly and execute with precision. Emphasis on preparation.",
        "program_description": "Elite D1 SEC program competing at the highest level with emphasis on defensive excellence. Playstyle: Physical defense, inside-out offensive approach, SEC-level competition. GPA Requirement: 3.5–4.0. Location: Columbia, SC.",
        "title": "Head Coach",
        "program_level": "D1"
    },
    {
        "name": "Clemson University",
        "email": "clemson@targetrecruit.system",
        "sport": "Basketball",
        "division": "D1",
        "conference": "ACC",
        "location": "Clemson, SC",
        "gpa_requirement": "3.7–4.0+",
        "coach_name": "Coach Eric Daniels",
        "coaching_style": "Strategic, analytics-driven approach that values efficiency and smart basketball. Uses data to inform decisions and optimize performance.",
        "teaching_style": "Extensive film study combined with situational repetitions. Players learn to make high-IQ decisions through analysis and practice. Focus on efficiency and spacing.",
        "program_description": "Top-tier D1 ACC program known for intelligent, efficient basketball and strong academics. Playstyle: Slow tempo, efficient shooting, spacing-focused offense, analytical approach. GPA Requirement: 3.7–4.0+. Location: Clemson, SC.",
        "title": "Head Coach",
        "program_level": "D1"
    },
    {
        "name": "University of South Carolina Beaufort",
        "email": "uscbeaufort@targetrecruit.system",
        "sport": "Basketball",
        "division": "D3",
        "conference": "N/A",
        "location": "Bluffton, SC",
        "gpa_requirement": "2.5–3.2",
        "coach_name": "Coach Tyler Greene",
        "coaching_style": "Developmental, supportive approach that prioritizes individual growth and team chemistry. Creates a positive environment for player development.",
        "teaching_style": "Focus on skill progression and fundamental development. Patient teaching style that builds players up step-by-step. Emphasis on proper technique and steady improvement.",
        "program_description": "Growing D3 program emphasizing player development and team-oriented basketball. Playstyle: Motion offense, team-oriented scoring, balanced attack. GPA Requirement: 2.5–3.2. Location: Bluffton, SC.",
        "title": "Head Coach",
        "program_level": "D3"
    },
    {
        "name": "Columbia College",
        "email": "columbiacollege@targetrecruit.system",
        "sport": "Basketball",
        "division": "D3",
        "conference": "N/A",
        "location": "Columbia, SC",
        "gpa_requirement": "2.5–3.3",
        "coach_name": "Coach Lisa Carter",
        "coaching_style": "Detail-oriented, structured approach with clear systems and expectations. Values precision and discipline in execution.",
        "teaching_style": "Teaching through repetition and fundamentals. Players master skills through consistent practice and attention to detail. Structured practice environment.",
        "program_description": "Structured D3 program built on fundamental basketball and defensive principles. Playstyle: Half-court offense, defensive discipline, structured sets. GPA Requirement: 2.5–3.3. Location: Columbia, SC.",
        "title": "Head Coach",
        "program_level": "D3"
    },
    {
        "name": "Spartanburg Methodist College",
        "email": "spartanburgmethodist@targetrecruit.system",
        "sport": "Basketball",
        "division": "JUCO",
        "conference": "N/A",
        "location": "Spartanburg, SC",
        "gpa_requirement": "2.0+",
        "coach_name": "Coach Kevin Brooks",
        "coaching_style": "Tough, results-driven approach that demands maximum effort and competitive intensity. Prepares players for next-level competition.",
        "teaching_style": "Heavy emphasis on conditioning and fast decision-making. Players learn to perform under pressure and fatigue. Focus on mental and physical toughness.",
        "program_description": "Competitive JUCO program preparing players for four-year opportunities. Playstyle: Fast tempo, aggressive defense, high-pressure system. GPA Requirement: 2.0+. Location: Spartanburg, SC.",
        "title": "Head Coach",
        "program_level": "JUCO"
    },
    {
        "name": "USC Salkehatchie",
        "email": "uscsalkehatchie@targetrecruit.system",
        "sport": "Basketball",
        "division": "JUCO",
        "conference": "N/A",
        "location": "Allendale, SC",
        "gpa_requirement": "2.0+",
        "coach_name": "Coach Anthony Miller",
        "coaching_style": "Player-first, mentorship-focused approach that prioritizes holistic development. Builds strong relationships and helps players grow on and off the court.",
        "teaching_style": "Individual development plans tailored to each player's needs. Personalized instruction and mentorship. Focus on long-term growth and preparation for next level.",
        "program_description": "Development-focused JUCO program with flexible system and individual attention. Playstyle: Transition-heavy offense, flexible system, adaptable to player strengths. GPA Requirement: 2.0+. Location: Allendale, SC.",
        "title": "Head Coach",
        "program_level": "JUCO"
    }
]

# Default password for all school accounts
DEFAULT_PASSWORD = "SchoolAccount2024!"

async def create_school_accounts():
    """Create all school coach accounts"""
    # Connect to MongoDB - use the same DB as the backend
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'test_database')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print(f"Creating school coach accounts in database: {db_name}\n")
    
    for school in SCHOOLS:
        print(f"Processing: {school['name']}")
        
        # Check if account already exists
        existing_user = await db.users.find_one({"email": school["email"]})
        if existing_user:
            print(f"  ⚠️  Account already exists for {school['name']}")
            continue
        
        # Create user account
        user_data = {
            "id": str(uuid4()),  # Add UUID for user ID
            "email": school["email"],
            "password": pwd_context.hash(DEFAULT_PASSWORD),
            "name": school["coach_name"],
            "role": "coach",
            "profile_complete": True,
            "is_school_placeholder": True,  # Flag to identify placeholder accounts
            "created_at": datetime.now(timezone.utc)
        }
        
        result = await db.users.insert_one(user_data)
        user_id = user_data["id"]  # Use the UUID we created
        
        # Create coach profile
        profile_data = {
            "user_id": user_id,
            "college": school["name"],
            "sport": school["sport"],
            "program_level": school["program_level"],
            "title": school["title"],
            "contact_phone": "",  # Can be added later when school claims account
            "style_of_play": school["teaching_style"],
            "style_of_coaching": school["coaching_style"],
            "program_description": school["program_description"],
            # Additional metadata
            "division": school["division"],
            "conference": school["conference"],
            "location": school["location"],
            "gpa_requirement": school["gpa_requirement"],
            "updated_at": datetime.now(timezone.utc)
        }
        
        await db.coach_profiles.insert_one(profile_data)
        
        print(f"  ✅ Created account: {school['email']}")
        print(f"     Password: {DEFAULT_PASSWORD}")
        print(f"     Coach: {school['coach_name']}")
        print(f"     Division: {school['division']} | GPA: {school['gpa_requirement']}")
        print()
    
    print("\n✅ All school accounts created successfully!")
    print(f"\nDefault password for all accounts: {DEFAULT_PASSWORD}")
    print("\nSchools can claim their accounts later by:")
    print("1. Logging in with their email and default password")
    print("2. Changing their password")
    print("3. Updating their profile information")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_school_accounts())
