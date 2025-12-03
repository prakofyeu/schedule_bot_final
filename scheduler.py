from apscheduler.schedulers.asyncio import AsyncIOScheduler
from bot import send_daily_schedule


scheduler = AsyncIOScheduler()

def start_scheduler():
    scheduler.add_job(send_daily_schedule, "cron", hour=22, minute=52)
    scheduler.start()