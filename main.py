from fastapi import FastAPI, Request
from bot import run_bot
from database import Base, engine
import asyncio
import threading
from scheduler import start_scheduler

app = FastAPI()

    
@app.on_event("startup")
async def startup():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    start_scheduler()
    threading.Thread(target=run_bot, daemon=True).start()
    
         

    
    

