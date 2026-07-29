import os

from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    Session
)


# ==========================================
# ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is missing from .env"
    )


# ==========================================
# DATABASE CONNECTION
# ==========================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


# ==========================================
# DATABASE TABLE
# ==========================================

class SubscriptionDB(Base):

    __tablename__ = "subscriptions"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    service = Column(
        String,
        nullable=False
    )


    plan = Column(
        String,
        nullable=False
    )


    price = Column(
        Float,
        nullable=False
    )


    billingDate = Column(
        String,
        nullable=False
    )


# Creates the table if it doesn't exist
Base.metadata.create_all(bind=engine)


# ==========================================
# DATABASE SESSION
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# PYDANTIC MODEL
# ==========================================

class Subscription(BaseModel):

    service: str
    plan: str
    price: float
    billingDate: str


# ==========================================
# FASTAPI
# ==========================================

app = FastAPI()


app.add_middleware(
    CORSMiddleware,

    # Fine while developing locally
    allow_origins=["https://subscription-tracker-frontend-two.vercel.app"],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"]
)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message":
        "Subscription Tracker API is running"
    }


# ==========================================
# GET ALL SUBSCRIPTIONS
# ==========================================

@app.get("/subscriptions")
def get_subscriptions(
    db: Session = Depends(get_db)
):

    subscriptions = (
        db.query(SubscriptionDB)
        .order_by(SubscriptionDB.id.desc())
        .all()
    )

    return subscriptions


# ==========================================
# GET ONE SUBSCRIPTION
# ==========================================

@app.get("/subscriptions/{subscription_id}")
def get_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):

    subscription = (
        db.query(SubscriptionDB)
        .filter(
            SubscriptionDB.id ==
            subscription_id
        )
        .first()
    )


    if not subscription:

        raise HTTPException(
            status_code=404,
            detail="Subscription not found"
        )


    return subscription


# ==========================================
# ADD SUBSCRIPTION
# ==========================================

@app.post("/subscriptions", status_code=201)
def add_subscription(
    subscription: Subscription,
    db: Session = Depends(get_db)
):

    new_subscription = SubscriptionDB(

        service=subscription.service,

        plan=subscription.plan,

        price=subscription.price,

        billingDate=subscription.billingDate

    )


    db.add(new_subscription)

    db.commit()

    db.refresh(new_subscription)


    return new_subscription


# ==========================================
# UPDATE SUBSCRIPTION
# ==========================================

@app.put("/subscriptions/{subscription_id}")
def update_subscription(
    subscription_id: int,
    updated_subscription: Subscription,
    db: Session = Depends(get_db)
):

    subscription = (
        db.query(SubscriptionDB)
        .filter(
            SubscriptionDB.id ==
            subscription_id
        )
        .first()
    )


    if not subscription:

        raise HTTPException(
            status_code=404,
            detail="Subscription not found"
        )


    subscription.service = (
        updated_subscription.service
    )

    subscription.plan = (
        updated_subscription.plan
    )

    subscription.price = (
        updated_subscription.price
    )

    subscription.billingDate = (
        updated_subscription.billingDate
    )


    db.commit()

    db.refresh(subscription)


    return subscription


# ==========================================
# DELETE SUBSCRIPTION
# ==========================================

@app.delete("/subscriptions/{subscription_id}")
def delete_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):

    subscription = (
        db.query(SubscriptionDB)
        .filter(
            SubscriptionDB.id ==
            subscription_id
        )
        .first()
    )


    if not subscription:

        raise HTTPException(
            status_code=404,
            detail="Subscription not found"
        )


    db.delete(subscription)

    db.commit()


    return {
        "message":
        "Subscription deleted successfully"
    }