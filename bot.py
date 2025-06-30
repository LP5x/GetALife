import discord
from discord.ext import commands, tasks
from datetime import datetime, timedelta
import json
import os
import aiohttp
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

DATA_FILE = 'users_data.json'
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump({}, f)

def load_data():
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def get_user_data(user_id):
    data = load_data()
    if str(user_id) not in data:
        data[str(user_id)] = {
            "wallet": 0,
            "bank": 0,
            "fd": 0,
            "fd_timestamp": None,
            "last_salary_time": None,
            "stocks": {},
            "bank_interest_timestamp": None,
            "streak": 0
        }
        save_data(data)
    return data[str(user_id)]

def update_user_data(user_id, user_data):
    data = load_data()
    data[str(user_id)] = user_data
    save_data(data)

@bot.command()
async def salary(ctx):
    user_id = ctx.author.id
    data = get_user_data(user_id)
    now = datetime.utcnow()

    if data['last_salary_time']:
        last_time = datetime.fromisoformat(data['last_salary_time'])
        if now - last_time < timedelta(hours=24):
            remaining = timedelta(hours=24) - (now - last_time)
            await ctx.send(f"You already claimed your salary. Try again in {remaining}.")
            return
        if now - last_time <= timedelta(hours=48):
            data['streak'] += 1
        else:
            data['streak'] = 1
    else:
        data['streak'] = 1

    base_salary = 1000
    bonus = data['streak'] * 50
    total = base_salary + bonus
    data['wallet'] += total
    data['last_salary_time'] = now.isoformat()
    update_user_data(user_id, data)
    await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} day(s).")

@bot.command()
async def balance(ctx):
    data = get_user_data(ctx.author.id)
    stocks_info = "\n".join([f"{symbol.upper()}: ${amount:.2f}" for symbol, amount in data['stocks'].items()]) or "None"
    await ctx.send(f"Wallet: ${data['wallet']:.2f}\nBank: ${data['bank']:.2f}\nFD: ${data['fd']:.2f}\nStocks:\n{stocks_info}")

@bot.command()
async def deposit_bank(ctx, amount: float):
    data = get_user_data(ctx.author.id)
    if data['wallet'] < amount:
        await ctx.send("Insufficient wallet balance.")
        return
    data['wallet'] -= amount
    data['bank'] += amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Deposited ${amount} into bank.")

@bot.command()
async def withdraw_bank(ctx, amount: float):
    data = get_user_data(ctx.author.id)
    if data['bank'] < amount:
        await ctx.send("Insufficient bank balance.")
        return
    data['bank'] -= amount
    data['wallet'] += amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Withdrew ${amount} from bank to wallet.")

@bot.command()
async def deposit_fd(ctx, amount: float):
    data = get_user_data(ctx.author.id)
    if data['wallet'] < amount:
        await ctx.send("Insufficient wallet balance.")
        return
    data['wallet'] -= amount
    data['fd'] += amount
    data['fd_timestamp'] = datetime.utcnow().isoformat()
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Deposited ${amount} into FD.")

@bot.command()
async def withdraw_fd(ctx):
    data = get_user_data(ctx.author.id)
    if data['fd'] <= 0:
        await ctx.send("You have no money in FD.")
        return
    amount = data['fd']
    data['wallet'] += amount
    data['fd'] = 0
    data['fd_timestamp'] = None
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Withdrew ${amount:.2f} from FD.")

@bot.command()
async def stock(ctx, symbol: str):
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                if result.get('c'):
                    await ctx.send(f"Current price of {symbol.upper()}: ${result['c']}")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")

@bot.command()
async def invest(ctx, symbol: str, amount: float):
    data = get_user_data(ctx.author.id)
    if data['wallet'] < amount:
        await ctx.send("Insufficient wallet balance.")
        return
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data['wallet'] -= amount
                    symbol = symbol.upper()
                    data['stocks'][symbol] = data['stocks'].get(symbol, 0) + amount
                    update_user_data(ctx.author.id, data)
                    await ctx.send(f"Invested ${amount} in {symbol} at ${price}.")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")

@bot.command()
async def sell(ctx, symbol: str):
    data = get_user_data(ctx.author.id)
    symbol = symbol.upper()
    if symbol not in data['stocks'] or data['stocks'][symbol] <= 0:
        await ctx.send(f"You don't own any shares of {symbol}.")
        return
    amount = data['stocks'][symbol]
    data['wallet'] += amount
    del data['stocks'][symbol]
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Sold all ${amount:.2f} of {symbol} and added to wallet.")

@bot.command()
async def leaderboard(ctx):
    guild = ctx.guild
    data = load_data()
    rankings = []

    for member in guild.members:
        if member.bot:
            continue
        user_id = str(member.id)
        if user_id in data:
            user_data = data[user_id]
            net = user_data['wallet'] + user_data['bank'] + user_data['fd'] + sum(user_data['stocks'].values())
            rankings.append((member.display_name, net))

    if not rankings:
        await ctx.send("No data available yet.")
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title=f"🏆 Leaderboard for {guild.name}",
        color=discord.Color.gold()
    )
    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(name=f"#{i} - {name}", value=f"Net Worth: ${net:,.2f}", inline=False)

    await ctx.send(embed=embed)

@tasks.loop(hours=24)
async def apply_fd_interest():
    all_data = load_data()
    now = datetime.utcnow()
    for user_id, data in all_data.items():
        if data['fd'] > 0 and data['fd_timestamp']:
            last_ts = datetime.fromisoformat(data['fd_timestamp'])
            days = (now - last_ts).days
            if days > 0:
                data['fd'] *= (1.05) ** days
                data['fd_timestamp'] = now.isoformat()
        if data['bank'] > 0:
            last_bank_ts = data.get('bank_interest_timestamp')
            if last_bank_ts:
                last_bank_ts = datetime.fromisoformat(last_bank_ts)
                days = (now - last_bank_ts).days
            else:
                days = 1
            if days > 0:
                data['bank'] *= (1.01) ** days
                data['bank_interest_timestamp'] = now.isoformat()
    save_data(all_data)

@bot.event
async def on_ready():
    apply_fd_interest.start()
    print(f"Bot is ready. Logged in as {bot.user}")

bot.run(TOKEN)
