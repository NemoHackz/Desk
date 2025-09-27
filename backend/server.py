from fastapi import FastAPI, APIRouter, HTTPException, Request, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone
import json
from passlib.context import CryptContext
# Stripe integration will be added later
# from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionResponse, CheckoutStatusResponse, CheckoutSessionRequest

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create the main app without a prefix
app = FastAPI(title="CloudPlay API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Stripe setup
stripe_api_key = os.environ.get('STRIPE_API_KEY', 'sk_test_emergent')

# Define subscription packages
SUBSCRIPTION_PACKAGES = {
    "basic": {"price": 9.99, "name": "Basic Plan", "features": ["Access to 100+ games", "1080p streaming", "1 device"]},
    "premium": {"price": 19.99, "name": "Premium Plan", "features": ["Access to 500+ games", "4K streaming", "3 devices", "Priority servers"]},
    "pro": {"price": 29.99, "name": "Pro Plan", "features": ["Access to 1000+ games", "4K streaming", "5 devices", "Priority servers", "Early access"]}
}

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    username: str
    password: str = Field(exclude=True)
    subscription_type: Optional[str] = None
    subscription_active: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login: Optional[datetime] = None

class UserCreate(BaseModel):
    email: str
    username: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    subscription_type: Optional[str] = None
    subscription_active: bool = False
    created_at: datetime

class Game(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    genre: str
    platform: str  # xbox, ps4, ps5, pc
    image_url: str
    rating: float
    featured: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class GameSession(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    game_id: str
    status: str  # "active", "paused", "ended"
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None

class PaymentTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    session_id: str
    amount: float
    currency: str
    package_type: str
    payment_status: str  # "pending", "paid", "failed", "expired"
    metadata: Optional[Dict] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# Authentication routes
@api_router.post("/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    hashed_password = hash_password(user_data.password)
    user = User(
        email=user_data.email,
        username=user_data.username,
        password=hashed_password
    )
    
    user_dict = user.dict()
    await db.users.insert_one(user_dict)
    
    return UserResponse(**user_dict)

@api_router.post("/auth/login", response_model=UserResponse)
async def login(login_data: UserLogin):
    # Find user
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user['password']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Update last login
    await db.users.update_one(
        {"email": login_data.email},
        {"$set": {"last_login": datetime.now(timezone.utc)}}
    )
    
    return UserResponse(**user)

# Games routes
@api_router.get("/games", response_model=List[Game])
async def get_games(platform: Optional[str] = None, featured: Optional[bool] = None):
    query = {}
    if platform:
        query["platform"] = platform
    if featured is not None:
        query["featured"] = featured
    
    games = await db.games.find(query).to_list(1000)
    return [Game(**game) for game in games]

@api_router.get("/games/{game_id}", response_model=Game)
async def get_game(game_id: str):
    game = await db.games.find_one({"id": game_id})
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return Game(**game)

# Game session routes
@api_router.post("/sessions/start")
async def start_game_session(user_id: str, game_id: str):
    # Check if user has active subscription
    user = await db.users.find_one({"id": user_id})
    if not user or not user.get('subscription_active'):
        raise HTTPException(status_code=403, detail="Active subscription required")
    
    # End any existing active sessions for this user
    await db.game_sessions.update_many(
        {"user_id": user_id, "status": "active"},
        {"$set": {"status": "ended", "ended_at": datetime.now(timezone.utc)}}
    )
    
    # Create new session
    session = GameSession(
        user_id=user_id,
        game_id=game_id,
        status="active"
    )
    
    await db.game_sessions.insert_one(session.dict())
    return {"message": "Game session started", "session_id": session.id}

@api_router.post("/sessions/{session_id}/end")
async def end_game_session(session_id: str):
    session = await db.game_sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    end_time = datetime.now(timezone.utc)
    duration = int((end_time - session['started_at']).total_seconds() / 60)
    
    await db.game_sessions.update_one(
        {"id": session_id},
        {
            "$set": {
                "status": "ended",
                "ended_at": end_time,
                "duration_minutes": duration
            }
        }
    )
    
    return {"message": "Game session ended", "duration_minutes": duration}

# Subscription routes
@api_router.get("/subscriptions/packages")
async def get_subscription_packages():
    return SUBSCRIPTION_PACKAGES

@api_router.post("/subscriptions/checkout")
async def create_checkout_session(request: Request, package_id: str):
    if package_id not in SUBSCRIPTION_PACKAGES:
        raise HTTPException(status_code=400, detail="Invalid package")
    
    # Get package details
    package = SUBSCRIPTION_PACKAGES[package_id]
    amount = package["price"]
    
    # Get host URL from request
    host_url = str(request.url_for('create_checkout_session')).replace('/api/subscriptions/checkout', '')
    
    # Create URLs
    success_url = f"{host_url}/success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{host_url}/pricing"
    
    # Initialize Stripe
    webhook_url = f"{host_url}/api/webhook/stripe"
    stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=webhook_url)
    
    # Create checkout session
    checkout_request = CheckoutSessionRequest(
        amount=amount,
        currency="usd",
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={
            "package_type": package_id,
            "package_name": package["name"]
        }
    )
    
    session = await stripe_checkout.create_checkout_session(checkout_request)
    
    # Store transaction
    transaction = PaymentTransaction(
        session_id=session.session_id,
        amount=amount,
        currency="usd",
        package_type=package_id,
        payment_status="pending",
        metadata=checkout_request.metadata
    )
    
    await db.payment_transactions.insert_one(transaction.dict())
    
    return {"url": session.url, "session_id": session.session_id}

@api_router.get("/subscriptions/status/{session_id}")
async def get_checkout_status(session_id: str):
    # Initialize Stripe
    stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url="")
    
    # Get status from Stripe
    checkout_status = await stripe_checkout.get_checkout_status(session_id)
    
    # Update transaction in database
    transaction = await db.payment_transactions.find_one({"session_id": session_id})
    if transaction and transaction["payment_status"] != "paid":
        new_status = "paid" if checkout_status.payment_status == "paid" else checkout_status.status
        
        await db.payment_transactions.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "payment_status": new_status,
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        # If payment is successful, activate subscription
        if checkout_status.payment_status == "paid" and "user_id" in transaction:
            await db.users.update_one(
                {"id": transaction["user_id"]},
                {
                    "$set": {
                        "subscription_type": transaction["package_type"],
                        "subscription_active": True
                    }
                }
            )
    
    return {
        "status": checkout_status.status,
        "payment_status": checkout_status.payment_status,
        "amount_total": checkout_status.amount_total,
        "currency": checkout_status.currency
    }

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    try:
        body = await request.body()
        stripe_signature = request.headers.get("Stripe-Signature")
        
        # Initialize Stripe
        stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url="")
        
        # Handle webhook
        webhook_response = await stripe_checkout.handle_webhook(body, stripe_signature)
        
        # Process the webhook event
        if webhook_response.event_type == "checkout.session.completed":
            # Update transaction
            await db.payment_transactions.update_one(
                {"session_id": webhook_response.session_id},
                {
                    "$set": {
                        "payment_status": "paid",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )
        
        return {"status": "success"}
    except Exception as e:
        logging.error(f"Webhook error: {str(e)}")
        raise HTTPException(status_code=400, detail="Webhook processing failed")

# Initialize sample games
@api_router.post("/admin/init-games")
async def initialize_games():
    sample_games = [
        Game(
            title="Cyberpunk 2077",
            description="An open-world, action-adventure RPG set in the dark future of Night City.",
            genre="RPG",
            platform="pc",
            image_url="https://images.unsplash.com/photo-1616668010115-8f8ce69a4d04",
            rating=4.2,
            featured=True
        ),
        Game(
            title="Halo Infinite",
            description="The legendary Halo series continues with Master Chief's greatest adventure yet.",
            genre="FPS",
            platform="xbox",
            image_url="https://images.unsplash.com/photo-1610041321461-37a7d578ebad",
            rating=4.5,
            featured=True
        ),
        Game(
            title="God of War",
            description="Join Kratos and Atreus on their journey through the Norse realms.",
            genre="Action",
            platform="ps5",
            image_url="https://images.pexels.com/photos/8728559/pexels-photo-8728559.jpeg",
            rating=4.8,
            featured=True
        ),
        Game(
            title="Forza Horizon 5",
            description="The ultimate racing experience in beautiful Mexico.",
            genre="Racing",
            platform="xbox",
            image_url="https://images.unsplash.com/photo-1655753963051-c98493376931",
            rating=4.6
        ),
        Game(
            title="Spider-Man: Miles Morales",
            description="Experience the rise of Miles Morales as he masters new powers.",
            genre="Action",
            platform="ps5",
            image_url="https://images.unsplash.com/photo-1580234811497-9df7fd2f357e",
            rating=4.7
        ),
        Game(
            title="Half-Life: Alyx",
            description="VR-exclusive adventure in the Half-Life universe.",
            genre="VR",
            platform="pc",
            image_url="https://images.pexels.com/photos/7562116/pexels-photo-7562116.jpeg",
            rating=4.9
        )
    ]
    
    # Clear existing games
    await db.games.delete_many({})
    
    # Insert sample games
    for game in sample_games:
        await db.games.insert_one(game.dict())
    
    return {"message": f"Initialized {len(sample_games)} games"}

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
