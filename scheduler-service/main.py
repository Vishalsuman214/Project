from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="Scheduler Service",
    description="Background Job Scheduling Service",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Scheduler Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "scheduler"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8005)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from .routes.scheduler import router as scheduler_router

app = FastAPI(
    title="Scheduler Service",
    description="Background Job Scheduling Service",
    version="1.0.0"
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
app.include_router(scheduler_router, prefix="/scheduler", tags=["scheduler"])

@app.get("/")
async def root():
    return {"message": "Scheduler Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "scheduler"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8005)
