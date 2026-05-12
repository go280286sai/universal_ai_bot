import uvicorn
from fastapi import FastAPI
from routers import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000", "http://localhost:3000", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api/v1", tags=["api"])

@app.get("/")
async def root():
    return {"message": "Service is running..."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
