from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models import Product, SearchHistory
from agent import run_agent

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MiniShop AI")

# Allow React frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health Check ───────────────────────

@app.get("/")
def root():
    return {"message": "Welcome to MiniShop AI!", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "app": "MiniShop AI"}


# ── Chat with AI Agent ─────────────────
class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    # Save to search history
    history = SearchHistory(query=request.message)
    db.add(history)
    db.commit()

    # Get AI response
    reply = run_agent(request.message)
    return {"reply": reply}


# ── Save a Product ─────────────────────
class ProductCreate(BaseModel):
    name:     str
    price:    float
    platform: str

@app.post("/products")
def save_product(product: ProductCreate, db: Session = Depends(get_db)):
    new = Product(**product.model_dump())
    db.add(new)
    db.commit()
    return {"saved": new.to_dict()}


# ── Get All Saved Products ─────────────
@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return {"products": [p.to_dict() for p in products]}


# ── Delete a Product ───────────────────
@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    db.delete(product)
    db.commit()
    return {"deleted": product_id}


# ── Search History ─────────────────────
@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    history = db.query(SearchHistory)\
        .order_by(SearchHistory.timestamp.desc())\
        .limit(10).all()
    return {"history": [h.to_dict() for h in history]}