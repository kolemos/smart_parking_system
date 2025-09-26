from fastapi import FastAPI
from app.database import engine, Base
from app.routers import parking
from sqlalchemy import text
import uvicorn
from dotenv import load_dotenv
load_dotenv()
from app_agent.agent import  run_agent , get_session_id , run_prompt


app = FastAPI(title="Smart Parking System")

# Create tables automatically 
@app.on_event("startup")
async def startup_event():
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("Database connected:", result.scalar())
        # async with engine.begin() as conn:
        #     await conn.run_sync(Base.metadata.create_all)
    except Exception as e:
        print("Database connection failed:", e)

# Register routers
app.include_router(parking.router)
# app.include_router(parking.router, prefix="/api/parking", tags=["Parking"])

# Root health check
@app.get("/")
def root():
    return {"message": "Smart Parking System is running"}

# 8 app agent route
@app.get("/agent")
async def query_agent(query: str,user_id: str):
    # response = await run_agent(query, user_id) 
    session_id = await get_session_id(user_id)
    response = await run_prompt(session_id, query, user_id)
    return {"query": query, "response": response}


def main():
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)


if __name__ == "__main__":
    main()
