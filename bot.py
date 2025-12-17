import os 
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from crud import *
from datetime import datetime, date, time

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot_app = Application.builder().token(BOT_TOKEN).build()
bot = Bot(token=BOT_TOKEN)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Привет. /add YYYY-MM-DD HH:MM названиеЗадачи - добавить задачу, /today - посмотреть задачи на сегодня")
    

async def hello(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Привет, {context.args[0]}")
    


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    replies = {
        "привет": "привет!",
        "где живет илья": "IP: 92.28.211.234 N: 43.7462 W: 12.4893 SS Number: 837204739 IPv6: fe80::5dcsd:: ef69::fb22::d9888%12 UPNP: Enabled DMZ: 10.112.42.15 MAC: 5A:78:3E:7E:00 ISP: Shaw®darkxseries7 DNS: 8.8.8.8,",
        "пока": "очень грустно прощаться"
    }
    for key in replies.keys():
        if key == update.message.text.lower():
            await update.message.reply_text(replies[key])
            return
    await update.message.reply_text("не понял")


async def send_daily_schedule():
    today = date.today()
    users = await get_all_users()
    for user_id in users:
        message = ""
        tasks = await find_overdue(user_id)
        if tasks:
            message = "Просроченные задачи на сегодня\n\n"
            for task in tasks:
                message += f"{task.name}" + "\n"
                message += f"{task.time}" + "\n\n"
                
        tasks = await get_task_by_date(user_id, today)
        if not tasks:
            message += "сегодня нет задач "
        else:
            message += "Задачи на сегодня\n\n"
            for task in tasks:
                message += f"{task.name}" + "\n"
                message += f"{task.time}" + "\n\n"
        await bot.send_message(chat_id=user_id, text=message)
                
        
    


async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    today = date.today()
    tasks = await get_task_by_date(update.effective_user.id, today)
    if not tasks:
        message = "на сегодня задач нет"
    else:
        message = "Задачи на сегодня: \n"
        for task in tasks:
            message += f"Время: {task.time}\n"
            message += f"Задача: {task.name}\n"

    await update.message.reply_text(message)   
    
async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if len(context.args) < 3:
            await update.message.reply_text("ты ввел не все данные ")
            return
        task_date = context.args[0]
        task_time = context.args[1]
        task_name = " ".join(context.args[2:])
        try:
            task_date = datetime.strptime(task_date, "%Y-%m-%d").date()
        except ValueError:
            await update.message.reply_text("ты ввел неправильную дату ")
            return
        try:
            task_time = time(int(task_time[:2]), int(task_time[3:]))
        except ValueError:
            await update.message.reply_text("ты ввел неправильное время ")
            return
        await create_task(update.effective_user.id, task_date, task_time, task_name)
        await update.message.reply_text("задача добавлена ")
        
        
    except Exception as e:
        await update.message.reply_text(f"ты вызвал ошибку {e}")
   
        
async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("ты не указал название")
        return
    task_name = " ".join(context.args)
    tasks = await find_by_name(update.effective_user.id, task_name)
    
    if not tasks:
        await update.message.reply_text("задач с таким именем нет")
        return
    
    if len(tasks) > 1:
        message = "С таким названием нашлось неколько задач: \n\n"
        for task in tasks:
            message += f"{task.name}\n{task.date}\n{task.time}\n"
            message += "уточни название задачи"
            await update.message.reply_text(message)
            return

    task = tasks[0]
    await mark_completed(task)
    await update.message.reply_text("Задача выполнена")
  
  

def run_bot():
    bot_app.add_handler(CommandHandler("start", start)) 
    bot_app.add_handler(CommandHandler("hello", hello))
    #bot_app.add_handler(MessageHandler(filters.TEXT& ~filters.COMMAND, reply))
    bot_app.add_handler(CommandHandler("add", add_task))
    bot_app.add_handler(CommandHandler("today", today))
    bot_app.run_polling()