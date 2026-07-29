from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# ==========================================
# CREATE FASTAPI APP
# ==========================================

app = FastAPI()


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# SUBSCRIPTION MODEL
# ==========================================

class Subscription(BaseModel):
    service: str
    plan: str
    price: float
    billingDate: str


# ==========================================
# TEMPORARY DATABASE
# ==========================================

subscriptions = [
    {
        "id": 1,
        "service": "Apple TV",
        "plan": "Premium Family",
        "price": 4.99,
        "billingDate": "2026-07-29"
    },
    {
        "id": 2,
        "service": "Dropbox",
        "plan": "Advanced",
        "price": 9.99,
        "billingDate": "2026-07-25"
    },
    {
        "id": 3,
        "service": "Amazon Prime",
        "plan": "Standard",
        "price": 7.49,
        "billingDate": "2026-07-19"
    }
]


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Subscription Tracker API is running"
    }


# ==========================================
# GET ALL SUBSCRIPTIONS
# ==========================================

@app.get("/subscriptions")
def get_subscriptions():

    return subscriptions


# ==========================================
# GET ONE SUBSCRIPTION
# ==========================================

@app.get("/subscriptions/{subscription_id}")
def get_subscription(subscription_id: int):

    for subscription in subscriptions:

        if subscription["id"] == subscription_id:
            return subscription


    raise HTTPException(
        status_code=404,
        detail="Subscription not found"
    )


# ==========================================
# ADD SUBSCRIPTION
# ==========================================

@app.post("/subscriptions", status_code=201)
def add_subscription(subscription: Subscription):

    if subscriptions:

        new_id = max(
            item["id"]
            for item in subscriptions
        ) + 1

    else:

        new_id = 1


    new_subscription = {
        "id": new_id,
        **subscription.model_dump()
    }


    subscriptions.append(new_subscription)


    return new_subscription


# ==========================================
# UPDATE SUBSCRIPTION
# ==========================================

@app.put("/subscriptions/{subscription_id}")
def update_subscription(
    subscription_id: int,
    updated_subscription: Subscription
):

    for subscription in subscriptions:

        if subscription["id"] == subscription_id:

            subscription["service"] = (
                updated_subscription.service
            )

            subscription["plan"] = (
                updated_subscription.plan
            )

            subscription["price"] = (
                updated_subscription.price
            )

            subscription["billingDate"] = (
                updated_subscription.billingDate
            )


            return subscription


    raise HTTPException(
        status_code=404,
        detail="Subscription not found"
    )


# ==========================================
# DELETE SUBSCRIPTION
# ==========================================

@app.delete("/subscriptions/{subscription_id}")
def delete_subscription(subscription_id: int):

    for subscription in subscriptions:

        if subscription["id"] == subscription_id:

            subscriptions.remove(subscription)

            return {
                "message":
                "Subscription deleted successfully"
            }


    raise HTTPException(
        status_code=404,
        detail="Subscription not found"
    )