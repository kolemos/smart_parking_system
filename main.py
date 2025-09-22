from fastapi import FastAPI
from app.database import engine, Base
from app.routers import parking
from sqlalchemy import text
import uvicorn
from dotenv import load_dotenv
load_dotenv()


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


# New endpoint to chat with LLM agent
# @app.post("/api/agent/query")
# async def ask_agent(query: str):
#     results = []
#     async for event in run_agent_query(query):
#         if event.is_text:
#             results.append({"type": "response", "content": event.text})
#     return {"answers": results}

# @app.post("/ask-agent")
# async def ask_agent(query: str):
#     results = []
#     async for event in agent.run_async(
#         user_id="user123",
#         session_id="session123",
#         new_message=query
#     ):
#         results.append(event)
#     return {"events": [str(r) for r in results]}


def main():
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)


if __name__ == "__main__":
    main()
