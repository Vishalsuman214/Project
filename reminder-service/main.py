from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager
from .database import init_database
from .routes.reminder import router as reminder_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_database()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Reminder Service",
    description="Reminder Management Service",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(reminder_router, prefix="/reminders", tags=["reminders"])

@app.get("/")
async def root():
    return {"message": "Reminder Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "reminder"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8004)
