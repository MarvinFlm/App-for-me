from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import jwt
from passlib.context import CryptContext
import hashlib

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "kawaii-couples-secret-key-2025"
ALGORITHM = "HS256"

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    partner_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    email: str
    name: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    partner_id: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class Event(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = None
    date: datetime
    created_by: str
    couple_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    date: datetime

class EventResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    date: datetime
    created_by: str

class Transaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    amount: float
    category: str
    type: str  # "expense" or "income"
    paid_by: str  # user_id who paid
    couple_id: str
    date: datetime
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TransactionCreate(BaseModel):
    title: str
    amount: float
    category: str
    type: str  # "expense" or "income"
    date: datetime
    description: Optional[str] = None

class TransactionResponse(BaseModel):
    id: str
    title: str
    amount: float
    category: str
    type: str
    paid_by: str
    date: datetime
    description: Optional[str] = None

class BudgetStats(BaseModel):
    total_income: float
    total_expenses: float
    balance: float
    expenses_by_category: dict
    recent_transactions: List[TransactionResponse]

# Helper functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_user_by_email(email: str):
    user = await db.users.find_one({"email": email})
    return user

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await db.users.find_one({"id": user_id})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return User(**user)

# Auth routes
@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        name=user_data.name
    )
    
    user_dict = user.dict()
    user_dict["hashed_password"] = hashed_password
    
    await db.users.insert_one(user_dict)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(**user.dict())
    )

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user = await get_user_by_email(user_data.email)
    if not user or not verify_password(user_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["id"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(**user)
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse(**current_user.dict())

# Transactions routes
@api_router.post("/transactions", response_model=TransactionResponse)
async def create_transaction(transaction_data: TransactionCreate, current_user: User = Depends(get_current_user)):
    transaction = Transaction(
        title=transaction_data.title,
        amount=transaction_data.amount,
        category=transaction_data.category,
        type=transaction_data.type,
        date=transaction_data.date,
        description=transaction_data.description,
        paid_by=current_user.id,
        couple_id=current_user.partner_id or current_user.id
    )
    
    await db.transactions.insert_one(transaction.dict())
    return TransactionResponse(**transaction.dict())

@api_router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(current_user: User = Depends(get_current_user)):
    couple_id = current_user.partner_id or current_user.id
    transactions = await db.transactions.find({"couple_id": couple_id}).to_list(1000)
    return [TransactionResponse(**transaction) for transaction in transactions]

@api_router.delete("/transactions/{transaction_id}")
async def delete_transaction(transaction_id: str, current_user: User = Depends(get_current_user)):
    couple_id = current_user.partner_id or current_user.id
    result = await db.transactions.delete_one({"id": transaction_id, "couple_id": couple_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"message": "Transaction deleted successfully"}

@api_router.get("/budget/stats", response_model=BudgetStats)
async def get_budget_stats(current_user: User = Depends(get_current_user)):
    couple_id = current_user.partner_id or current_user.id
    
    # Get all transactions for the couple
    transactions = await db.transactions.find({"couple_id": couple_id}).to_list(1000)
    
    total_income = sum(t["amount"] for t in transactions if t["type"] == "income")
    total_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense")
    balance = total_income - total_expenses
    
    # Group expenses by category
    expenses_by_category = {}
    for transaction in transactions:
        if transaction["type"] == "expense":
            category = transaction["category"]
            expenses_by_category[category] = expenses_by_category.get(category, 0) + transaction["amount"]
    
    # Get recent transactions (last 10)
    recent_transactions = sorted(transactions, key=lambda x: x["created_at"], reverse=True)[:10]
    
    return BudgetStats(
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        expenses_by_category=expenses_by_category,
        recent_transactions=[TransactionResponse(**t) for t in recent_transactions]
    )

# Events routes
@api_router.post("/events", response_model=EventResponse)
async def create_event(event_data: EventCreate, current_user: User = Depends(get_current_user)):
    event = Event(
        title=event_data.title,
        description=event_data.description,
        date=event_data.date,
        created_by=current_user.id,
        couple_id=current_user.partner_id or current_user.id
    )
    
    await db.events.insert_one(event.dict())
    return EventResponse(**event.dict())

@api_router.get("/events", response_model=List[EventResponse])
async def get_events(current_user: User = Depends(get_current_user)):
    couple_id = current_user.partner_id or current_user.id
    events = await db.events.find({"couple_id": couple_id}).to_list(1000)
    return [EventResponse(**event) for event in events]

@api_router.delete("/events/{event_id}")
async def delete_event(event_id: str, current_user: User = Depends(get_current_user)):
    couple_id = current_user.partner_id or current_user.id
    result = await db.events.delete_one({"id": event_id, "couple_id": couple_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"message": "Event deleted successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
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