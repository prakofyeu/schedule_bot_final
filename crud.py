from models import Task
from sqlalchemy.future import select
from database import SessionLocal
from datetime import datetime
from sqlalchemy import or_, and_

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
    
async def mark_completed(task: Task):
    async with SessionLocal() as session:
        task.completed = True
        session.add(task)
        await session.commit()
        

async def find_by_name(user_id: int, task_name: str):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Task).where(
                Task.user_id==user_id, Task.completed==False, Task.name.ilike(f"%{task_name}%")).order_by(Task.date, Task.time)
        )
        return result.scalars().all()
    
    
    
async def find_overdue(user_id: int):
    now = datetime.now()
    current_date = now.date()
    current_time = now.time()
    async with SessionLocal() as session:
        result = await session.execute(
            select(Task).where(
                Task.user_id == user_id,
                Task.completed == False,
                or_(
                    Task.date < current_date,
                    and_(Task.date == current_date, Task.time < current_time)
                )
            ).order_by(Task.date, Task.time)
        )
        return result.scalars().all()
    
#найти все задачи на заданный день время которых находится в промежутке с 11.00 до 16.00 или с 19.00 до 23.00