from models import Task
from sqlalchemy.future import select
from database import SessionLocal

async def create_task(user_id, date, time, name):
    async with SessionLocal() as session:
        new_task = Task(user_id=user_id, date=date, time=time, name=name)
        session.add(new_task)
        await session.commit()
     
        
async def get_task_by_date(user_id, date):
    async with SessionLocal() as session:
        result = await session.execute(select(Task).where(Task.date==date, Task.user_id==user_id))
        return result.scalars().all()
    
    
async def get_all_users():
    async with SessionLocal() as session:
        result = await session.execute(select(Task.user_id).distinct())
        return result.scalars().all()
