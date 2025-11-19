from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

users = {
    "ali": {"pin":1234, "balance":5000},
    "abbas": {"pin":1111, "balance":3000},
    "esra": {"pin":2222, "balance":10000}    
}

class UserAuth(BaseModel):
    username: str
    pin_number: int

@app.get("/")
async def read_root():
    return {"message": "Bank API running"}

@app.post("/authenticate")
async def authenticate_user(user_auth: UserAuth):
    username = user_auth.username
    pin_number = user_auth.pin_number

    if username in users and users[username]["pin"] == pin_number:
        return {"username": username, "bank_balance": users[username]["balance"]}
    else:
        return {"error": "Invalid Credentials"}

class DepositRequest(BaseModel):
    username: str
    amount: float

@app.post("/deposit")
async def deposit_money(deposit_req: DepositRequest):
    username = deposit_req.username
    amount = deposit_req.amount

    if username in users:
        users[username]["balance"] += amount
        return {"bank_balance": users[username]["balance"]}
    else:
        return {"error": "User not found"}

class BankTransferRequest(BaseModel):
    sender_name: str
    sender_pin: int
    recipient_name: str
    amount: float

@app.post("/bank-transfer")
async def bank_transfer(transfer_req: BankTransferRequest):
    sender = transfer_req.sender_name
    sender_pin = transfer_req.sender_pin
    recipient = transfer_req.recipient_name
    amount = transfer_req.amount

    # Authenticate sender
    if sender not in users or users[sender]["pin"] != sender_pin:
        return {"error": "Invalid sender credentials"}

    # Check if recipient exists
    if recipient not in users:
        return {"error": f"Recipient user '{recipient}' not found"}

    # Check for sufficient balance
    if users[sender]["balance"] < amount:
        return {"error": f"Insufficient balance for {sender}"}

    # Perform the transfer
    users[sender]["balance"] -= amount
    users[recipient]["balance"] += amount

    return {
        "message": "Bank transfer successful",
        "sender_new_balance": users[sender]["balance"],
        "recipient_new_balance": users[recipient]["balance"],
    }
