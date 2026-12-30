from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, customers ,transactions 
app = FastAPI(title="PasalKhata API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "PasalKhata"}

app.include_router( 
    auth.router
) 
app.include_router ( 
    customers.router  
) 
app.include_router(
    transactions.router
)
@app.get("/")
def root () : 
    return {"message": "PasalKhata backend is running"}