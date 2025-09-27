from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="GameZap API", description="Gaming Performance Optimization Platform")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class OptimizationCategory(str, Enum):
    FPS = "fps"
    NETWORK = "network"
    SYSTEM = "system"
    GPU = "gpu"
    CPU = "cpu"
    MEMORY = "memory"

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

# Models
class OptimizationTip(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    category: OptimizationCategory
    difficulty: DifficultyLevel
    impact_score: int = Field(ge=1, le=10)  # 1-10 impact rating
    steps: List[str]
    requirements: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    estimated_improvement: str  # e.g., "10-20% FPS boost"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OptimizationTipCreate(BaseModel):
    title: str
    description: str
    category: OptimizationCategory
    difficulty: DifficultyLevel
    impact_score: int = Field(ge=1, le=10)
    steps: List[str]
    requirements: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    estimated_improvement: str

class UserOptimization(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    tip_id: str
    applied: bool = False
    notes: str = ""
    applied_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserOptimizationCreate(BaseModel):
    tip_id: str
    applied: bool = False
    notes: str = ""

class SystemSpecs(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    cpu: str
    gpu: str
    ram: str
    storage: str
    os: str
    monitor_resolution: str
    target_fps: int = 60
    current_fps: Optional[int] = None
    ping: Optional[int] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SystemSpecsCreate(BaseModel):
    cpu: str
    gpu: str
    ram: str
    storage: str
    os: str
    monitor_resolution: str
    target_fps: int = 60
    current_fps: Optional[int] = None
    ping: Optional[int] = None

# Helper function to prepare data for MongoDB
def prepare_for_mongo(data: dict) -> dict:
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    if isinstance(data.get('updated_at'), datetime):
        data['updated_at'] = data['updated_at'].isoformat()
    if isinstance(data.get('applied_at'), datetime):
        data['applied_at'] = data['applied_at'].isoformat()
    return data

# Routes
@api_router.get("/")
async def root():
    return {"message": "GameZap API - Boost Your Gaming Performance!"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "GameZap API"}

# Optimization Tips Routes
@api_router.post("/optimization-tips", response_model=OptimizationTip)
async def create_optimization_tip(tip: OptimizationTipCreate):
    tip_dict = tip.dict()
    tip_obj = OptimizationTip(**tip_dict)
    tip_data = prepare_for_mongo(tip_obj.dict())
    await db.optimization_tips.insert_one(tip_data)
    return tip_obj

@api_router.get("/optimization-tips", response_model=List[OptimizationTip])
async def get_optimization_tips(
    category: Optional[OptimizationCategory] = None,
    difficulty: Optional[DifficultyLevel] = None,
    min_impact: Optional[int] = None
):
    query = {}
    if category:
        query["category"] = category
    if difficulty:
        query["difficulty"] = difficulty
    if min_impact:
        query["impact_score"] = {"$gte": min_impact}
    
    tips = await db.optimization_tips.find(query).sort("impact_score", -1).to_list(100)
    return [OptimizationTip(**tip) for tip in tips]

@api_router.get("/optimization-tips/{tip_id}", response_model=OptimizationTip)
async def get_optimization_tip(tip_id: str):
    tip = await db.optimization_tips.find_one({"id": tip_id})
    if not tip:
        raise HTTPException(status_code=404, detail="Optimization tip not found")
    return OptimizationTip(**tip)

@api_router.get("/optimization-tips/category/{category}", response_model=List[OptimizationTip])
async def get_tips_by_category(category: OptimizationCategory):
    tips = await db.optimization_tips.find({"category": category}).sort("impact_score", -1).to_list(50)
    return [OptimizationTip(**tip) for tip in tips]

# System Specs Routes
@api_router.post("/system-specs", response_model=SystemSpecs)
async def create_system_specs(specs: SystemSpecsCreate):
    specs_dict = specs.dict()
    specs_obj = SystemSpecs(**specs_dict)
    specs_data = prepare_for_mongo(specs_obj.dict())
    await db.system_specs.insert_one(specs_data)
    return specs_obj

@api_router.get("/system-specs/{user_id}", response_model=SystemSpecs)
async def get_system_specs(user_id: str):
    specs = await db.system_specs.find_one({"user_id": user_id})
    if not specs:
        raise HTTPException(status_code=404, detail="System specs not found")
    return SystemSpecs(**specs)

# User Optimizations Routes
@api_router.post("/user-optimizations", response_model=UserOptimization)
async def create_user_optimization(optimization: UserOptimizationCreate, user_id: str = "default_user"):
    opt_dict = optimization.dict()
    opt_dict["user_id"] = user_id
    if optimization.applied:
        opt_dict["applied_at"] = datetime.now(timezone.utc)
    opt_obj = UserOptimization(**opt_dict)
    opt_data = prepare_for_mongo(opt_obj.dict())
    await db.user_optimizations.insert_one(opt_data)
    return opt_obj

@api_router.get("/user-optimizations/{user_id}", response_model=List[UserOptimization])
async def get_user_optimizations(user_id: str = "default_user"):
    optimizations = await db.user_optimizations.find({"user_id": user_id}).to_list(100)
    return [UserOptimization(**opt) for opt in optimizations]

# Analytics Routes
@api_router.get("/analytics/categories")
async def get_category_stats():
    pipeline = [
        {"$group": {
            "_id": "$category",
            "count": {"$sum": 1},
            "avg_impact": {"$avg": "$impact_score"}
        }},
        {"$sort": {"count": -1}}
    ]
    results = await db.optimization_tips.aggregate(pipeline).to_list(10)
    return results

@api_router.get("/analytics/popular-tips")
async def get_popular_tips():
    # Most applied optimizations
    pipeline = [
        {"$group": {
            "_id": "$tip_id",
            "applications": {"$sum": 1}
        }},
        {"$sort": {"applications": -1}},
        {"$limit": 10}
    ]
    results = await db.user_optimizations.aggregate(pipeline).to_list(10)
    return results

# Seed data endpoint
@api_router.post("/seed-data")
async def seed_optimization_data():
    # Check if data already exists
    existing = await db.optimization_tips.count_documents({})
    if existing > 0:
        return {"message": "Data already seeded", "count": existing}
    
    sample_tips = [
        {
            "title": "Disable Windows Game Mode",
            "description": "Windows Game Mode can sometimes cause performance issues and stuttering in games. Disabling it can improve FPS consistency.",
            "category": "system",
            "difficulty": "beginner",
            "impact_score": 6,
            "steps": [
                "Open Windows Settings (Win + I)",
                "Go to Gaming > Game Mode",
                "Turn off Game Mode toggle",
                "Restart your computer"
            ],
            "requirements": ["Windows 10/11"],
            "warnings": ["May reduce Xbox Game Bar functionality"],
            "estimated_improvement": "5-15% FPS improvement"
        },
        {
            "title": "Set High Performance Power Plan",
            "description": "Switching to High Performance power plan ensures your CPU runs at maximum speed, improving gaming performance.",
            "category": "cpu",
            "difficulty": "beginner",
            "impact_score": 8,
            "steps": [
                "Open Control Panel",
                "Go to Power Options",
                "Select 'High performance' plan",
                "Or create custom plan with max CPU state at 100%"
            ],
            "requirements": ["Administrator access"],
            "warnings": ["Increased power consumption and heat"],
            "estimated_improvement": "10-25% FPS boost"
        },
        {
            "title": "Close Background Applications",
            "description": "Background applications consume CPU and RAM resources. Closing unnecessary programs can significantly boost gaming performance.",
            "category": "system",
            "difficulty": "beginner",
            "impact_score": 7,
            "steps": [
                "Open Task Manager (Ctrl + Shift + Esc)",
                "Go to Processes tab",
                "Identify high CPU/Memory usage apps",
                "End unnecessary processes",
                "Disable startup programs in Startup tab"
            ],
            "requirements": ["Task Manager access"],
            "warnings": ["Don't close system-critical processes"],
            "estimated_improvement": "15-30% FPS improvement"
        },
        {
            "title": "Update Graphics Drivers",
            "description": "Latest graphics drivers often include game-specific optimizations and performance improvements.",
            "category": "gpu",
            "difficulty": "beginner",
            "impact_score": 9,
            "steps": [
                "Visit NVIDIA or AMD official website",
                "Download latest drivers for your GPU",
                "Use DDU to clean old drivers (recommended)",
                "Install new drivers and restart"
            ],
            "requirements": ["Internet connection", "GPU model identification"],
            "warnings": ["Backup current drivers before updating"],
            "estimated_improvement": "20-40% FPS boost"
        },
        {
            "title": "Enable XMP/DOCP for RAM",
            "description": "Enable XMP (Intel) or DOCP (AMD) profiles to run your RAM at rated speeds instead of default JEDEC speeds.",
            "category": "memory",
            "difficulty": "intermediate",
            "impact_score": 8,
            "steps": [
                "Enter BIOS/UEFI (usually Del or F2 during boot)",
                "Find XMP or DOCP settings",
                "Enable Profile 1 or Auto",
                "Save and exit BIOS",
                "Verify in CPU-Z or Windows Memory Diagnostic"
            ],
            "requirements": ["Compatible RAM and motherboard"],
            "warnings": ["May cause instability if RAM is faulty", "Backup BIOS settings"],
            "estimated_improvement": "5-20% FPS improvement"
        },
        {
            "title": "Optimize GPU Control Panel Settings",
            "description": "Adjust NVIDIA Control Panel or AMD Software settings for maximum gaming performance.",
            "category": "gpu",
            "difficulty": "intermediate",
            "impact_score": 7,
            "steps": [
                "Open NVIDIA Control Panel or AMD Software",
                "Go to 3D Settings or Gaming section",
                "Set Power Management to 'Prefer maximum performance'",
                "Set Texture filtering to 'High performance'",
                "Disable V-Sync globally",
                "Set Multi-display to 'Single display performance'"
            ],
            "requirements": ["NVIDIA or AMD GPU"],
            "warnings": ["May increase power consumption and heat"],
            "estimated_improvement": "10-25% FPS boost"
        },
        {
            "title": "Use Ethernet Instead of Wi-Fi",
            "description": "Wired connection provides lower latency and more stable connection for online gaming.",
            "category": "network",
            "difficulty": "beginner",
            "impact_score": 9,
            "steps": [
                "Connect Ethernet cable from router to PC",
                "Disable Wi-Fi in Windows Network settings",
                "Test ping with 'ping google.com' in command prompt",
                "Enable QoS on router if available"
            ],
            "requirements": ["Ethernet cable", "Router with Ethernet ports"],
            "warnings": ["May require longer cable for desktop PCs"],
            "estimated_improvement": "30-70% ping reduction"
        },
        {
            "title": "Change DNS Servers",
            "description": "Switching to faster DNS servers like Cloudflare or Google DNS can reduce connection latency.",
            "category": "network",
            "difficulty": "beginner",
            "impact_score": 5,
            "steps": [
                "Open Network and Internet settings",
                "Go to Ethernet or Wi-Fi properties",
                "Set DNS to manual",
                "Primary: 1.1.1.1, Secondary: 1.0.0.1 (Cloudflare)",
                "Or Primary: 8.8.8.8, Secondary: 8.8.4.4 (Google)",
                "Save and restart network adapter"
            ],
            "requirements": ["Administrator access"],
            "warnings": ["May affect access to some local network resources"],
            "estimated_improvement": "5-20ms ping reduction"
        },
        {
            "title": "Disable Fullscreen Optimizations",
            "description": "Windows fullscreen optimizations can cause input lag and FPS drops. Disabling them can improve responsiveness.",
            "category": "fps",
            "difficulty": "intermediate",
            "impact_score": 6,
            "steps": [
                "Right-click on game executable",
                "Go to Properties > Compatibility",
                "Check 'Disable fullscreen optimizations'",
                "Check 'Run this program as administrator'",
                "Apply and restart game"
            ],
            "requirements": ["Game executable access"],
            "warnings": ["May affect Alt+Tab functionality"],
            "estimated_improvement": "Reduced input lag and smoother FPS"
        },
        {
            "title": "Set CPU Priority to High",
            "description": "Increasing CPU priority for games ensures they get more processing time, improving performance.",
            "category": "cpu",
            "difficulty": "intermediate",
            "impact_score": 6,
            "steps": [
                "Launch your game",
                "Open Task Manager (Ctrl + Shift + Esc)",
                "Find game process in Details tab",
                "Right-click and set Priority to 'High'",
                "Use ProcessLasso for permanent settings"
            ],
            "requirements": ["Administrator access"],
            "warnings": ["Don't set to Realtime - may freeze system"],
            "estimated_improvement": "5-15% FPS improvement"
        }
    ]
    
    # Convert to OptimizationTip objects and insert
    tips_to_insert = []
    for tip_data in sample_tips:
        tip_obj = OptimizationTip(**tip_data)
        tips_to_insert.append(prepare_for_mongo(tip_obj.dict()))
    
    await db.optimization_tips.insert_many(tips_to_insert)
    
    return {"message": "Sample optimization data seeded successfully", "count": len(tips_to_insert)}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
