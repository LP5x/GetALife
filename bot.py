
# --- ADMIN COMMANDS FOR Affan (Your friendly neighbourhood celestial) ---
ADMIN_ID = "727786733500104715"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

import discord
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta
import json
import math
import os
import aiohttp
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
import firebase_admin
from firebase_admin import credentials, db

# Initialize Firebase only if not already initialized
cred = credentials.Certificate("firebaseshit.json")
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        "databaseURL": "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"
    })

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# --- ADMIN SLASH COMMANDS ---
# List of allowed role names for admin commands (edit as needed)

# --- ADMIN ROLES CONFIG ---
ALLOWED_ADMIN_ROLE_NAMES = ["moderator", "owner"]  # Lowercase role names
ALLOWED_ADMIN_ROLE_IDS = ["1387711928700506152", "1387709555756105801"]  # Role IDs as strings

def has_allowed_role(interaction: discord.Interaction):
    if not interaction.guild:
        return False
    member = interaction.guild.get_member(interaction.user.id)
    if not member:
        return False
    for role in member.roles:
        if role.name.lower() in ALLOWED_ADMIN_ROLE_NAMES:
            return True
        if str(role.id) in ALLOWED_ADMIN_ROLE_IDS:
            return True
    return False

@bot.tree.command(name="give_money", description="[Admin] Give money to any user (wallet)")
@app_commands.describe(user="User to give money to", amount="Amount to give")
async def give_money_slash(interaction: discord.Interaction, user: discord.User, amount: float):
    if not has_allowed_role(interaction):
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
        return
    if amount <= 0:
        await interaction.response.send_message("Amount must be positive.", ephemeral=True)
        return
    # Try to get Member object for mention formatting, fallback to User
    member = None
    if interaction.guild:
        member = interaction.guild.get_member(user.id)
    if member is None:
        member = user
    data = get_user_data(user.id)
    data['wallet'] += amount
    update_user_data(user.id, data)
    await interaction.response.send_message(f"Gave ${amount:.2f} to {member.mention} (wallet).", ephemeral=True)

@bot.tree.command(name="give_stock", description="[Admin] Give stock investment to any user")
@app_commands.describe(user="User to give stock to", symbol="Stock symbol", amount="Amount to invest in the stock")
async def give_stock_slash(interaction: discord.Interaction, user: discord.User, symbol: str, amount: float):
    if not has_allowed_role(interaction):
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
        return
    if amount <= 0:
        await interaction.response.send_message("Amount must be positive.", ephemeral=True)
        return
    symbol = symbol.upper()
    # Try to get Member object for mention formatting, fallback to User
    member = None
    if interaction.guild:
        member = interaction.guild.get_member(user.id)
    if member is None:
        member = user
    
    # Get current stock price
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data = get_user_data(user.id)
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    shares = amount / price
                    data['stocks'][symbol]['shares'] += shares
                    data['stocks'][symbol]['invested'] += amount
                    update_user_data(user.id, data)
                    await interaction.response.send_message(f"Gave ${amount:.2f} worth of {symbol} ({shares:.4f} shares at ${price:.2f}) to {member.mention}.", ephemeral=True)
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

# --- ADMIN CLASSIC COMMANDS ---
@bot.command()
async def give_money(ctx, user: discord.Member, amount: float):
    """Admin only: Give money to any user (wallet)."""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("You are not authorized to use this command.")
        return
    if amount <= 0:
        await ctx.send("Amount must be positive.")
        return
    data = get_user_data(user.id)
    data['wallet'] += amount
    update_user_data(user.id, data)
    await ctx.send(f"Gave ${amount:.2f} to {user.mention} (wallet).")

@bot.command()
async def give_stock(ctx, user: discord.Member, symbol: str, amount: float):
    """Admin only: Give stock investment to any user."""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("You are not authorized to use this command.")
        return
    if amount <= 0:
        await ctx.send("Amount must be positive.")
        return
    symbol = symbol.upper()
    
    # Get current stock price
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data = get_user_data(user.id)
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    shares = amount / price
                    data['stocks'][symbol]['shares'] += shares
                    data['stocks'][symbol]['invested'] += amount
                    update_user_data(user.id, data)
                    await ctx.send(f"Gave ${amount:.2f} worth of {symbol} ({shares:.4f} shares at ${price:.2f}) to {user.mention}.")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")
# Custom help command
@bot.command(name="help")
async def help_command(ctx):
    embed = discord.Embed(title="💰 GetAlife Bot Help", description="Financial simulation bot with salary, banking, investments & more!", color=discord.Color.blue())
    
    # Basic Commands
    embed.add_field(
        name="💵 Basic Commands",
        value="`!salary` or `!sal` - Claim your salary (12h cooldown, streak bonus)\n`!balance` or `!bal` - Show your complete financial status",
        inline=False
    )
    
    # Banking Commands
    embed.add_field(
        name="🏦 Banking Commands",
        value="`!deposit_bank` or `!dbk <amount>` - Deposit money to bank\n`!withdraw_bank` or `!wbk <amount>` - Withdraw money from bank",
        inline=False
    )
    
    # Fixed Deposit Commands
    embed.add_field(
        name="📈 Fixed Deposit Commands",
        value="`!deposit_fd` or `!dfd <amount> [duration]` - Create FD (7-365 days)\n`!withdraw_fd` or `!wfd [fd_number]` - Withdraw specific FD\n`!fd_status` - Check all active FDs",
        inline=False
    )
    
    # Stock Commands
    embed.add_field(
        name="📊 Stock Commands",
        value="`!stock <symbol>` - Get current stock price\n`!invest` or `!inv <symbol> <amount>` - Invest in stocks\n`!sell <symbol> <shares>` - Sell stock shares\n`!portfolio` or `!pf` - View your portfolio\n`!track_stock <symbol>` - Track stock in channel",
        inline=False
    )
    
    # Social Commands
    embed.add_field(
        name="🏆 Social Commands",
        value="`!leaderboard` - Server wealth leaderboard",
        inline=False
    )
    
    # Slash Commands
    embed.add_field(
        name="⚡ Slash Commands",
        value="All commands also available as `/command` - Type `/` to see the full list with descriptions and options!",
        inline=False
    )
    
    # Admin Commands (if user has admin role or is in admin list)
    if (any(role.name.lower() in ["moderator", "owner"] or str(role.id) in ["1387711928700506152", "1387709555756105801"] for role in ctx.author.roles) or 
        str(ctx.author.id) in ADMIN_IDS):
        embed.add_field(
            name="🔧 Admin Commands",
            value="`!give_money <user> <amount>` - Give money to user\n`!give_stock <user> <symbol> <amount>` - Give stock investment to user",
            inline=False
        )
    
    embed.set_footer(text="💡 Tip: Maintain salary streaks by claiming within 24 hours!")
    await ctx.send(embed=embed)

TRACKED_STOCKS_FILE = os.path.join('data', 'tracked_stocks.json')
def load_tracked_stocks():
    if not os.path.exists(TRACKED_STOCKS_FILE):
        with open(TRACKED_STOCKS_FILE, 'w') as f:
            json.dump({}, f)
    with open(TRACKED_STOCKS_FILE, 'r') as f:
        return json.load(f)
def save_tracked_stocks(data):
    with open(TRACKED_STOCKS_FILE, 'w') as f:
        json.dump(data, f, indent=4)
@bot.command()
async def track_stock(ctx, symbol: str):
    symbol = symbol.upper()
    tracked = load_tracked_stocks()
    channel_id = str(ctx.channel.id)
    if channel_id not in tracked:
        tracked[channel_id] = {}
    if symbol in tracked[channel_id]:
        await ctx.send(f"Already tracking {symbol} in this channel.")
        return
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    tracked[channel_id][symbol] = price
                    save_tracked_stocks(tracked)
                    await ctx.send(f"Started tracking {symbol} at ${price:.2f} in this channel.")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")

@bot.tree.command(name="track_stock", description="Track a stock in this channel and get price updates.")
async def track_stock_slash(interaction: discord.Interaction, symbol: str):
    symbol = symbol.upper()
    tracked = load_tracked_stocks()
    channel_id = str(interaction.channel.id)
    if channel_id not in tracked:
        tracked[channel_id] = {}
    if symbol in tracked[channel_id]:
        await interaction.response.send_message(f"Already tracking {symbol} in this channel.", ephemeral=True)
        return
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    tracked[channel_id][symbol] = price
                    save_tracked_stocks(tracked)
                    await interaction.response.send_message(f"Started tracking {symbol} at ${price:.2f} in this channel.")
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)
@tasks.loop(seconds=60)
async def stock_tracking_loop():
    tracked = load_tracked_stocks()
    for channel_id, stocks in tracked.items():
        channel = bot.get_channel(int(channel_id))
        if not channel:
            continue
        for symbol in list(stocks.keys()):
            url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            price = result.get('c')
                            if price is not None:
                                last_price = stocks[symbol]
                                if price != last_price:
                                    await channel.send(f"🔔 {symbol} price update: ${last_price:.2f} → ${price:.2f}")
                                    stocks[symbol] = price
            except Exception as e:
                continue
    save_tracked_stocks(tracked)



@bot.tree.command(name="hello", description="Say hello with a slash command!")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"Hello, {interaction.user.mention}!")

DATA_DIR = 'data'
DATA_FILE = os.path.join(DATA_DIR, 'users_data.json')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump({}, f)

def get_user_data(user_id):
    user_ref = db.reference(f'users/{user_id}')
    user_data = user_ref.get()

    # New FD structure: list of FDs per user
    default_data = {
        "wallet": 0,
        "bank": 0,
        "fds": [],  # List of FD dicts: {amount, start, duration, rate, matured}
        "last_salary_time": None,
        "stocks": {},
        "bank_interest_timestamp": None,
        "streak": 0
    }

    if not user_data:
        user_data = default_data
    else:
        # Migrate old FD fields if present
        if "fd" in user_data and user_data["fd"] > 0:
            fd_obj = {
                "amount": user_data["fd"],
                "start": user_data.get("fd_timestamp", datetime.utcnow().isoformat()),
                "duration": 7,  # default 7 days
                "rate": 0.05,   # default 5% per day
                "matured": False
            }
            user_data.setdefault("fds", []).append(fd_obj)
            user_data["fd"] = 0
            user_data["fd_timestamp"] = None
        for key, value in default_data.items():
            if key not in user_data:
                user_data[key] = value

    user_ref.set(user_data)
    return user_data

def update_user_data(user_id, user_data):
    ref = db.reference(f'users/{user_id}')
    ref.set(user_data)

def load_data():
    return db.reference('users').get() or {}

def save_data(data):
    db.reference('users').set(data)



@bot.command(aliases=['sal'])
async def salary(ctx):
    user_id = ctx.author.id
    data = get_user_data(user_id)
    now = datetime.utcnow()

    if data['last_salary_time']:
        last_time = datetime.fromisoformat(data['last_salary_time'])
        if now - last_time < timedelta(hours=12):
            remaining = timedelta(hours=12) - (now - last_time)
            await ctx.send(f"You already claimed your salary. Try again in {remaining}.")
            return
        if now - last_time <= timedelta(hours=24):
            data['streak'] += 1
        else:
            data['streak'] = 0
    else:
        data['streak'] = 0

    base_salary = 1000
    bonus = data['streak'] * 50
    total = base_salary + bonus
    data['wallet'] += total
    data['last_salary_time'] = now.isoformat()
    update_user_data(user_id, data)
    await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")


@bot.command(aliases=['bal'])
async def balance(ctx):
    user_id = ctx.author.id
    data = get_user_data(user_id)

    wallet = data.get("wallet", 0.0)
    bank = data.get("bank", 0.0)
    fds = data.get("fds", [])

    # FD summary (robust to legacy/migrated FDs)
    if fds:
        fd_lines = []
        now = datetime.utcnow()
        for i, fd in enumerate(fds):
            if fd.get("isWithdrawn", False):
                continue
            # Defensive: handle legacy FDs
            amount = fd.get("amount", fd.get("fd", 0.0))
            duration = fd.get("duration", 7)
            rate = fd.get("interestRate", fd.get("rate", 0.05))
            start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
            mature_str = fd.get("matureTime")
            try:
                start = datetime.fromisoformat(start_str) if start_str else None
            except Exception:
                start = None
            try:
                mature_time = datetime.fromisoformat(mature_str) if mature_str else (start + timedelta(days=duration) if start else None)
            except Exception:
                mature_time = None
            if mature_time and now and start:
                days_left = max(0, (mature_time - now).days)
                payout = amount * ((1 + rate) ** duration)
                status = "Matured" if now >= mature_time else f"{days_left}d left"
                fd_lines.append(f"FD#{i+1}: ${amount:.2f} → ${payout:.2f} ({duration}d @ {rate*100:.2f}%/d) [{status}]")
            else:
                # Legacy/unknown FD
                fd_lines.append(f"FD#{i+1}: ${amount:.2f} (legacy FD, details unavailable)")
        fd_info = "\n".join(fd_lines) if fd_lines else "None"
    else:
        fd_info = "None"

    # Format stock holdings correctly
    if data.get('stocks'):
        stocks_info = "\n".join([
            f"{symbol.upper()}: {info.get('shares', 0):.4f} shares, Invested: ${info.get('invested', 0):.2f}"
            for symbol, info in data['stocks'].items()
        ])
    else:
        stocks_info = "None"

    message = (
        f"**Your Balance:**\n"
        f"💵 Wallet: ${wallet:.2f}\n"
        f"🏦 Bank: ${bank:.2f}\n"
        f"📈 Fixed Deposits:\n{fd_info}\n"
        f"📊 Stocks:\n{stocks_info}"
    )

    await ctx.send(message)


@bot.command(aliases=['dbk'])
async def deposit_bank(ctx, amount: float):
    data = get_user_data(ctx.author.id)
    if data['wallet'] < amount:
        await ctx.send("Insufficient wallet balance.")
        return
    data['wallet'] -= amount
    data['bank'] += amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Deposited ${amount} into bank.")

@bot.command(aliases=['wbk'])
async def withdraw_bank(ctx, amount: float):
    data = get_user_data(ctx.author.id)
    if data['bank'] < amount:
        await ctx.send("Insufficient bank balance.")
        return
    data['bank'] -= amount
    data['wallet'] += amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Withdrew ${amount} from bank to wallet.")


@bot.command(aliases=['dfd'])
async def deposit_fd(ctx, amount: float, duration: int = 7):
    """
    Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
    Usage: !deposit_fd <amount> [duration]
    """
    data = get_user_data(ctx.author.id)
    if data['wallet'] < amount:
        await ctx.send("Insufficient wallet balance.")
        return
    if duration < 1 or duration > 365:
        await ctx.send("Duration must be between 1 and 365 days.")
        return
    # Interest rate by duration
    if duration < 30:
        rate = 0.05
    elif duration < 60:
        rate = 0.07
    else:
        rate = 0.10
    now = datetime.utcnow()
    mature_time = now + timedelta(days=duration)
    fd_obj = {
        "amount": amount,
        "interestRate": rate,
        "duration": duration,
        "startTime": now.isoformat(),
        "matureTime": mature_time.isoformat(),
        "isWithdrawn": False
    }
    data['wallet'] -= amount
    data.setdefault("fds", []).append(fd_obj)
    update_user_data(ctx.author.id, data)
    await ctx.send(f"FD created: ${amount} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.")


# --- FD WITHDRAWAL LOGIC FOR SINGLE FD WITH EARLY PENALTY ---
def withdraw_single_fd(user_data, fd_index, penalty_rate=0.20):
    """
    Withdraw a specific FD by index for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (success, message, fd_result or None)
    fd_result: dict with fd info, payout, penalty_applied (bool), penalty_amount
    """
    now = datetime.utcnow()
    fds = user_data.get("fds", [])
    if fd_index < 0 or fd_index >= len(fds):
        return False, "Invalid FD number.", None
    fd = fds[fd_index]
    if fd.get("isWithdrawn", False):
        return False, "This FD is already withdrawn.", None
    amount = fd.get("amount", 0)
    interest_rate = fd.get("interestRate", fd.get("rate", 0.05))
    duration = fd.get("duration", 7)
    mature_time = fd.get("matureTime")
    if isinstance(mature_time, str):
        try:
            mature_time = datetime.fromisoformat(mature_time)
        except Exception:
            mature_time = None
    # Attempt to reconstruct mature_time if missing/invalid
    if not mature_time:
        # Try to reconstruct from startTime/start and duration
        start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
        try:
            start = datetime.fromisoformat(start_str) if start_str else None
        except Exception:
            start = None
        if start and duration:
            mature_time = start + timedelta(days=duration)
            fd["matureTime"] = mature_time.isoformat()
        else:
            # Mark as withdrawn and skip
            fd["isWithdrawn"] = True
            return False, "This FD is legacy/corrupted and has been skipped. It cannot be withdrawn.", None
    # Check maturity
    if now >= mature_time:
        payout = amount * ((1 + interest_rate) ** duration)
        penalty_applied = False
        penalty_amount = 0
    else:
        penalty_amount = amount * penalty_rate
        payout = amount - penalty_amount
        penalty_applied = True
    fd["isWithdrawn"] = True
    user_data["wallet"] += payout
    fd_result = {
        "fd": fd,
        "payout": payout,
        "penalty_applied": penalty_applied,
        "penalty_amount": penalty_amount
    }
    return True, None, fd_result

# --- FD WITHDRAWAL LOGIC WITH EARLY PENALTY ---
def withdraw_fd(user_data, penalty_rate=0.20):
    """
    Withdraw all non-withdrawn FDs for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (total_payout, list_of_fd_results)
    Each fd_result: dict with fd info, payout, penalty_applied (bool), penalty_amount
    """
    now = datetime.utcnow()
    total_payout = 0
    fd_results = []
    for fd in user_data.get("fds", []):
        if fd.get("isWithdrawn", False):
            continue
        amount = fd.get("amount", 0)
        interest_rate = fd.get("interestRate", fd.get("rate", 0.05))
        duration = fd.get("duration", 7)
        mature_time = fd.get("matureTime")
        if isinstance(mature_time, str):
            mature_time = datetime.fromisoformat(mature_time)
        # Check maturity
        if now >= mature_time:
            payout = amount * ((1 + interest_rate) ** duration)
            penalty_applied = False
            penalty_amount = 0
        else:
            penalty_amount = amount * penalty_rate
            payout = amount - penalty_amount
            penalty_applied = True
        fd["isWithdrawn"] = True
        total_payout += payout
        fd_results.append({
            "fd": fd,
            "payout": payout,
            "penalty_applied": penalty_applied,
            "penalty_amount": penalty_amount
        })
    user_data["wallet"] += total_payout
    return total_payout, fd_results


# Withdraw a specific FD by number (classic command)
@bot.command(aliases=['wfd'])
async def withdraw_fd(ctx, fd_number: int = None):
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    if not active_fds:
        await ctx.send("You have no active FDs.")
        return
    if fd_number is None:
        # Show list of active FDs
        msg = "Your active FDs:\n"
        for i, fd in enumerate(fds):
            if fd.get("isWithdrawn", False):
                continue
            amount = fd.get("amount", 0)
            duration = fd.get("duration", 7)
            rate = fd.get("interestRate", fd.get("rate", 0.05))
            mature_time = fd.get("matureTime")
            if isinstance(mature_time, str):
                mature_time = datetime.fromisoformat(mature_time)
            now = datetime.utcnow()
            days_left = max(0, (mature_time - now).days)
            status = "Matured" if now >= mature_time else f"{days_left}d left"
            msg += f"FD#{i+1}: ${amount:.2f} | {duration}d @ {rate*100:.2f}%/d | {status}\n"
        msg += "\nTo withdraw, use: !withdraw_fd <fd_number> (e.g. !withdraw_fd 2)"
        await ctx.send(msg)
        return
    fd_index = fd_number - 1
    success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
    if not success:
        await ctx.send(error_msg)
        return
    update_user_data(ctx.author.id, data)
    fd = fd_result["fd"]
    if fd_result["penalty_applied"]:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} (Early withdrawal, 20% penalty: -${fd_result['penalty_amount']:.2f})")
    else:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} ({fd['duration']}d @ {fd['interestRate']*100:.2f}%/d)")
    await ctx.send(msg)
@bot.command()
async def fd_status(ctx):
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    if not fds or all(fd.get("isWithdrawn", False) for fd in fds):
        await ctx.send("No active FDs.")
        return
    now = datetime.utcnow()
    lines = []
    for i, fd in enumerate(fds):
        if fd.get("isWithdrawn", False):
            continue
        mature_time = datetime.fromisoformat(fd["matureTime"])
        time_left = mature_time - now
        days_left = max(0, (mature_time - now).days)
        lines.append(f"FD#{i+1}: ${fd['amount']:.2f} | {fd['duration']}d @ {fd['interestRate']*100:.2f}%/d | {days_left}d left")
    if lines:
        await ctx.send("\n".join(lines))
    else:
        await ctx.send("No active FDs.")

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

@bot.command(aliases=['inv'])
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
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    data['stocks'][symbol]['invested'] += amount
                    data['stocks'][symbol]['shares'] += amount / price
                    update_user_data(ctx.author.id, data)
                    await ctx.send(f"Invested ${amount:.2f} in {symbol} at ${price:.2f} per share.")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")


@bot.command()
async def sell(ctx, symbol: str, shares: float):
    symbol = symbol.upper()
    data = get_user_data(ctx.author.id)

    if symbol not in data['stocks'] or data['stocks'][symbol]['shares'] < shares:
        await ctx.send(f"You don't own enough shares of {symbol} to sell {shares}.")
        return

    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                await ctx.send("Error fetching stock data.")
                return
            result = await resp.json()
            price = result.get('c')
            if not price:
                await ctx.send("Invalid stock symbol.")
                return

            stock = data['stocks'][symbol]
            total_shares = stock['shares']
            invested_total = stock['invested']

            proportion = shares / total_shares
            value_now = shares * price
            invested_part = invested_total * proportion
            gain = value_now - invested_part
            gain_percent = (gain / invested_part * 100) if invested_part else 0

            # Update user data
            data['wallet'] += value_now
            stock['shares'] -= shares
            stock['invested'] -= invested_part

            if stock['shares'] <= 0:
                del data['stocks'][symbol]

            update_user_data(ctx.author.id, data)

            await ctx.send(
                f"Sold {shares:.2f} shares of {symbol} at ${price:.2f} each.\n"
                f"> Value: `${value_now:.2f}`\n"
                f"> Gain/Loss: `${gain:+.2f}` ({gain_percent:+.2f}%)"
            )


@bot.command()
async def leaderboard(ctx):
    guild = ctx.guild
    data = load_data()
    rankings = []

    for member in guild.members:
        if member.bot:
            continue
        
        # Try both string and integer user IDs
        user_data = None
        user_id_str = str(member.id)
        user_id_int = member.id
        
        if data:
            if user_id_str in data:
                user_data = data[user_id_str]
            elif str(user_id_int) in data:
                user_data = data[str(user_id_int)]
            # Also try getting data directly from Firebase if not in loaded data
            else:
                user_data = get_user_data(member.id)
                # Only include if they have non-zero values
                if (user_data.get('wallet', 0) == 0 and 
                    user_data.get('bank', 0) == 0 and 
                    not user_data.get('fds', []) and 
                    not user_data.get('stocks', {})):
                    continue
        
        if user_data:
            # Calculate net worth properly
            wallet = user_data.get('wallet', 0)
            bank = user_data.get('bank', 0)
            
            # Calculate FD value (all active FDs)
            fd_value = 0
            fds = user_data.get('fds', [])
            for fd in fds:
                if not fd.get('isWithdrawn', False):
                    fd_value += fd.get('amount', 0)
            
            # Calculate stock value (invested amount)
            stock_value = 0
            stocks = user_data.get('stocks', {})
            for symbol, info in stocks.items():
                stock_value += info.get('invested', 0)
            
            net = wallet + bank + fd_value + stock_value
            if net > 0:  # Only include users with positive net worth
                rankings.append((member.display_name, net))

    if not rankings:
        await ctx.send("No users with financial data found yet. Use `!salary` to start earning!")
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title=f"🏆 Leaderboard for {guild.name}",
        color=discord.Color.gold()
    )
    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(name=f"#{i} - {name}", value=f"Net Worth: ${net:,.2f}", inline=False)

    await ctx.send(embed=embed)
    
@bot.command(aliases=['pf'])
async def portfolio(ctx):
    user_id = str(ctx.author.id)
    data = get_user_data(user_id)

    if not data["stocks"]:
        await ctx.send("You don't own any stocks.")
        return

    message = "**📊 Your Portfolio:**\n"
    total_current_value = 0
    total_invested = 0

    async with aiohttp.ClientSession() as session:
        for symbol, info in data["stocks"].items():
            shares = info['shares']
            invested = info['invested']

            try:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
                async with session.get(url) as resp:
                    if resp.status != 200:
                        await ctx.send(f"Error fetching data for {symbol}")
                        continue
                    result = await resp.json()
                    price = result.get('c')
                    if not price:
                        await ctx.send(f"No data found for {symbol}")
                        continue

                current_value = shares * price
                gain_loss = current_value - invested
                gain_loss_percent = (gain_loss / invested) * 100 if invested else 0

                total_current_value += current_value
                total_invested += invested

                message += (
                    f"\n**{symbol.upper()}**:\n"
                    f"• Shares: {shares:.4f}\n"
                    f"• Invested: ${invested:.2f}\n"
                    f"• Price: ${price:.2f}\n"
                    f"• Value: ${current_value:.2f}\n"
                    f"• Gain/Loss: ${gain_loss:+.2f} ({gain_loss_percent:+.2f}%)\n"
                )

            except Exception as e:
                await ctx.send(f"Error processing {symbol}: {e}")
                continue

    overall_gain = total_current_value - total_invested
    overall_percent = (overall_gain / total_invested) * 100 if total_invested else 0

    message += (
        f"\n**📈 Total Invested**: ${total_invested:.2f}"
        f"\n**💰 Current Value**: ${total_current_value:.2f}"
        f"\n**📊 Overall Gain/Loss**: ${overall_gain:.2f} ({overall_percent:+.2f}%)"
    )

    await ctx.send(message)

    
@tasks.loop(hours=24)
async def apply_fd_interest():
    all_data = load_data()
    now = datetime.utcnow()
    for user_id, data in all_data.items():
        # FD interest: nothing to do, FDs are handled at creation/withdrawal now
        # This block is kept for compatibility and future logic if needed
        # Bank interest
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

# --- SLASH COMMANDS START ---
@bot.tree.command(name="salary", description="Claim your salary (12h cooldown, streak bonus)")
async def salary_slash(interaction: discord.Interaction):
    try:
        user_id = interaction.user.id
        data = get_user_data(user_id)
        now = datetime.utcnow()
        if data['last_salary_time']:
            last_time = datetime.fromisoformat(data['last_salary_time'])
            if now - last_time < timedelta(hours=12):
                remaining = timedelta(hours=12) - (now - last_time)
                await interaction.response.send_message(f"You already claimed your salary. Try again in {remaining}.", ephemeral=True)
                return
            if now - last_time <= timedelta(hours=24):
                data['streak'] += 1
            else:
                data['streak'] = 0
        else:
            data['streak'] = 0
        base_salary = 1000
        bonus = data['streak'] * 50
        total = base_salary + bonus
        data['wallet'] += total
        data['last_salary_time'] = now.isoformat()
        update_user_data(user_id, data)
        await interaction.response.send_message(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).", ephemeral=True)
    except Exception as e:
        print(f"Error in /salary: {e}")
        try:
            await interaction.response.send_message("An error occurred while processing your request.", ephemeral=True)
        except:
            pass

@bot.tree.command(name="balance", description="Show your wallet, bank, FD, and stocks balance")
async def balance_slash(interaction: discord.Interaction):
    try:
        user_id = interaction.user.id
        data = get_user_data(user_id)
        wallet = data.get("wallet", 0.0)
        bank = data.get("bank", 0.0)
        fds = data.get("fds", [])
        # FD summary (robust to legacy/migrated FDs)
        if fds:
            fd_lines = []
            now = datetime.utcnow()
            for i, fd in enumerate(fds):
                if fd.get("isWithdrawn", False):
                    continue
                amount = fd.get("amount", fd.get("fd", 0.0))
                duration = fd.get("duration", 7)
                rate = fd.get("interestRate", fd.get("rate", 0.05))
                start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
                mature_str = fd.get("matureTime")
                try:
                    start = datetime.fromisoformat(start_str) if start_str else None
                except Exception:
                    start = None
                try:
                    mature_time = datetime.fromisoformat(mature_str) if mature_str else (start + timedelta(days=duration) if start else None)
                except Exception:
                    mature_time = None
                if mature_time and now and start:
                    days_left = max(0, (mature_time - now).days)
                    payout = amount * ((1 + rate) ** duration)
                    status = "Matured" if now >= mature_time else f"{days_left}d left"
                    fd_lines.append(f"FD#{i+1}: ${amount:.2f} → ${payout:.2f} ({duration}d @ {rate*100:.2f}%/d) [{status}]")
                else:
                    fd_lines.append(f"FD#{i+1}: ${amount:.2f} (legacy FD, details unavailable)")
            fd_info = "\n".join(fd_lines) if fd_lines else "None"
        else:
            fd_info = "None"
        if data.get('stocks'):
            stocks_info = "\n".join([
                f"{symbol.upper()}: {info.get('shares', 0):.4f} shares, Invested: ${info.get('invested', 0):.2f}"
                for symbol, info in data['stocks'].items()
            ])
        else:
            stocks_info = "None"
        message = (
            f"**Your Balance:**\n"
            f"💵 Wallet: ${wallet:.2f}\n"
            f"🏦 Bank: ${bank:.2f}\n"
            f"📈 Fixed Deposits:\n{fd_info}\n"
            f"📊 Stocks:\n{stocks_info}"
        )
        await interaction.response.send_message(message, ephemeral=True)
    except Exception as e:
        print(f"Error in /balance: {e}")
        try:
            await interaction.response.send_message("An error occurred while processing your request.", ephemeral=True)
        except:
            pass

@bot.tree.command(name="deposit_bank", description="Deposit money from wallet to bank")
@app_commands.describe(amount="Amount to deposit")
async def deposit_bank_slash(interaction: discord.Interaction, amount: float):
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
        return
    data['wallet'] -= amount
    data['bank'] += amount
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Deposited ${amount} into bank.", ephemeral=True)

@bot.tree.command(name="withdraw_bank", description="Withdraw money from bank to wallet")
@app_commands.describe(amount="Amount to withdraw")
async def withdraw_bank_slash(interaction: discord.Interaction, amount: float):
    data = get_user_data(interaction.user.id)
    if data['bank'] < amount:
        await interaction.response.send_message("Insufficient bank balance.", ephemeral=True)
        return
    data['bank'] -= amount
    data['wallet'] += amount
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Withdrew ${amount} from bank to wallet.", ephemeral=True)

@bot.tree.command(name="deposit_fd", description="Deposit money from wallet to fixed deposit")
@app_commands.describe(amount="Amount to deposit in FD", duration="Duration in days (1-365)")
async def deposit_fd_slash(interaction: discord.Interaction, amount: float, duration: int = 7):
    """
    Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
    """
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
        return
    if duration < 1 or duration > 365:
        await interaction.response.send_message("Duration must be between 1 and 365 days.", ephemeral=True)
        return
    # Interest rate by duration
    if duration < 30:
        rate = 0.05
    elif duration < 60:
        rate = 0.07
    else:
        rate = 0.10
    now = datetime.utcnow()
    mature_time = now + timedelta(days=duration)
    fd_obj = {
        "amount": amount,
        "interestRate": rate,
        "duration": duration,
        "startTime": now.isoformat(),
        "matureTime": mature_time.isoformat(),
        "isWithdrawn": False
    }
    data['wallet'] -= amount
    data.setdefault("fds", []).append(fd_obj)
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"FD created: ${amount} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.", ephemeral=True)


# Withdraw a specific FD by number (slash command)
from discord import SelectOption
from discord.ui import View, Select

@bot.tree.command(name="withdraw_fd", description="Withdraw a specific FD by number")
@app_commands.describe(fd_number="FD number to withdraw (see /fd_status)")
async def withdraw_fd_slash(interaction: discord.Interaction, fd_number: int = None):
    data = get_user_data(interaction.user.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    if not active_fds:
        await interaction.response.send_message("You have no active FDs.", ephemeral=True)
        return
    if fd_number is None:
        # Show list of active FDs
        msg = "Your active FDs:\n"
        for i, fd in enumerate(fds):
            if fd.get("isWithdrawn", False):
                continue
            amount = fd.get("amount", 0)
            duration = fd.get("duration", 7)
            rate = fd.get("interestRate", fd.get("rate", 0.05))
            mature_time = fd.get("matureTime")
            if isinstance(mature_time, str):
                mature_time = datetime.fromisoformat(mature_time)
            now = datetime.utcnow()
            days_left = max(0, (mature_time - now).days)
            status = "Matured" if now >= mature_time else f"{days_left}d left"
            msg += f"FD#{i+1}: ${amount:.2f} | {duration}d @ {rate*100:.2f}%/d | {status}\n"
        msg += "\nTo withdraw, use: /withdraw_fd fd_number:<number> (e.g. /withdraw_fd fd_number:2)"
        await interaction.response.send_message(msg, ephemeral=True)
        return
    fd_index = fd_number - 1
    success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
    if not success:
        await interaction.response.send_message(error_msg, ephemeral=True)
        return
    update_user_data(interaction.user.id, data)
    fd = fd_result["fd"]
    if fd_result["penalty_applied"]:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} (Early withdrawal, 20% penalty: -${fd_result['penalty_amount']:.2f})")
    else:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} ({fd['duration']}d @ {fd['interestRate']*100:.2f}%/d)")
    await interaction.response.send_message(msg, ephemeral=True)
@bot.tree.command(name="fd_status", description="Show all active (non-withdrawn) FDs and time remaining until maturity.")
async def fd_status_slash(interaction: discord.Interaction):
    data = get_user_data(interaction.user.id)
    fds = data.get("fds", [])
    if not fds or all(fd.get("isWithdrawn", False) for fd in fds):
        await interaction.response.send_message("No active FDs.", ephemeral=True)
        return
    now = datetime.utcnow()
    lines = []
    for i, fd in enumerate(fds):
        if fd.get("isWithdrawn", False):
            continue
        mature_time = datetime.fromisoformat(fd["matureTime"])
        days_left = max(0, (mature_time - now).days)
        lines.append(f"FD#{i+1}: ${fd['amount']:.2f} | {fd['duration']}d @ {fd['interestRate']*100:.2f}%/d | {days_left}d left")
    if lines:
        await interaction.response.send_message("\n".join(lines), ephemeral=True)
    else:
        await interaction.response.send_message("No active FDs.", ephemeral=True)

@bot.tree.command(name="stock", description="Get the current price of a stock symbol")
@app_commands.describe(symbol="Stock symbol (e.g. AAPL)")
async def stock_slash(interaction: discord.Interaction, symbol: str):
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                if result.get('c'):
                    await interaction.response.send_message(f"Current price of {symbol.upper()}: ${result['c']}", ephemeral=True)
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

@bot.tree.command(name="invest", description="Invest money in a stock")
@app_commands.describe(symbol="Stock symbol", amount="Amount to invest")
async def invest_slash(interaction: discord.Interaction, symbol: str, amount: float):
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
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
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    data['stocks'][symbol]['invested'] += amount
                    data['stocks'][symbol]['shares'] += amount / price
                    update_user_data(interaction.user.id, data)
                    await interaction.response.send_message(f"Invested ${amount:.2f} in {symbol} at ${price:.2f} per share.", ephemeral=True)
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

@bot.tree.command(name="sell", description="Sell shares of a stock you own")
@app_commands.describe(symbol="Stock symbol", shares="Number of shares to sell")
async def sell_slash(interaction: discord.Interaction, symbol: str, shares: float):
    symbol = symbol.upper()
    data = get_user_data(interaction.user.id)
    if symbol not in data['stocks'] or data['stocks'][symbol]['shares'] < shares:
        await interaction.response.send_message(f"You don't own enough shares of {symbol} to sell {shares}.", ephemeral=True)
        return
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)
                return
            result = await resp.json()
            price = result.get('c')
            if not price:
                await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                return
            stock = data['stocks'][symbol]
            total_shares = stock['shares']
            invested_total = stock['invested']
            proportion = shares / total_shares
            value_now = shares * price
            invested_part = invested_total * proportion
            gain = value_now - invested_part
            gain_percent = (gain / invested_part * 100) if invested_part else 0
            data['wallet'] += value_now
            stock['shares'] -= shares
            stock['invested'] -= invested_part
            if stock['shares'] <= 0:
                del data['stocks'][symbol]
            update_user_data(interaction.user.id, data)
            await interaction.response.send_message(
                f"Sold {shares:.2f} shares of {symbol} at ${price:.2f} each.\n"
                f"> Value: `${value_now:.2f}`\n"
                f"> Gain/Loss: `${gain:+.2f}` ({gain_percent:+.2f}%)",
                ephemeral=True
            )

@bot.tree.command(name="leaderboard", description="Show the server leaderboard by net worth")
async def leaderboard_slash(interaction: discord.Interaction):
    guild = interaction.guild
    data = load_data()
    rankings = []
    for member in guild.members:
        if member.bot:
            continue
        
        # Try both string and integer user IDs
        user_data = None
        user_id_str = str(member.id)
        user_id_int = member.id
        
        if data:
            if user_id_str in data:
                user_data = data[user_id_str]
            elif str(user_id_int) in data:
                user_data = data[str(user_id_int)]
            # Also try getting data directly from Firebase if not in loaded data
            else:
                user_data = get_user_data(member.id)
                # Only include if they have non-zero values
                if (user_data.get('wallet', 0) == 0 and 
                    user_data.get('bank', 0) == 0 and 
                    not user_data.get('fds', []) and 
                    not user_data.get('stocks', {})):
                    continue
        
        if user_data:
            # Calculate net worth properly
            wallet = user_data.get('wallet', 0)
            bank = user_data.get('bank', 0)
            
            # Calculate FD value (all active FDs)
            fd_value = 0
            fds = user_data.get('fds', [])
            for fd in fds:
                if not fd.get('isWithdrawn', False):
                    fd_value += fd.get('amount', 0)
            
            # Calculate stock value (invested amount)
            stock_value = 0
            stocks = user_data.get('stocks', {})
            for symbol, info in stocks.items():
                stock_value += info.get('invested', 0)
            
            net = wallet + bank + fd_value + stock_value
            if net > 0:  # Only include users with positive net worth
                rankings.append((member.display_name, net))
    if not rankings:
        await interaction.response.send_message("No users with financial data found yet. Use `/salary` to start earning!", ephemeral=True)
        return
    rankings.sort(key=lambda x: x[1], reverse=True)
    embed = discord.Embed(
        title=f"🏆 Leaderboard for {guild.name}",
        color=discord.Color.gold()
    )
    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(name=f"#{i} - {name}", value=f"Net Worth: ${net:,.2f}", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="portfolio", description="Show your stock portfolio and gains/losses")
async def portfolio_slash(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    data = get_user_data(user_id)
    if not data["stocks"]:
        await interaction.response.send_message("You don't own any stocks.", ephemeral=True)
        return
    message = "**📊 Your Portfolio:**\n"
    total_current_value = 0
    total_invested = 0
    async with aiohttp.ClientSession() as session:
        for symbol, info in data["stocks"].items():
            shares = info['shares']
            invested = info['invested']
            try:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
                async with session.get(url) as resp:
                    if resp.status != 200:
                        await interaction.response.send_message(f"Error fetching data for {symbol}", ephemeral=True)
                        continue
                    result = await resp.json()
                    price = result.get('c')
                    if not price:
                        await interaction.response.send_message(f"No data found for {symbol}", ephemeral=True)
                        continue
                current_value = shares * price
                gain_loss = current_value - invested
                gain_loss_percent = (gain_loss / invested) * 100 if invested else 0
                total_current_value += current_value
                total_invested += invested
                message += (
                    f"\n**{symbol.upper()}**:\n"
                    f"• Shares: {shares:.4f}\n"
                    f"• Invested: ${invested:.2f}\n"
                    f"• Price: ${price:.2f}\n"
                    f"• Value: ${current_value:.2f}\n"
                    f"• Gain/Loss: ${gain_loss:+.2f} ({gain_loss_percent:+.2f}%)\n"
                )
            except Exception as e:
                await interaction.response.send_message(f"Error processing {symbol}: {e}", ephemeral=True)
                continue
    overall_gain = total_current_value - total_invested
    overall_percent = (overall_gain / total_invested) * 100 if total_invested else 0
    message += (
        f"\n**📈 Total Invested**: ${total_invested:.2f}"
        f"\n**💰 Current Value**: ${total_current_value:.2f}"
        f"\n**📊 Overall Gain/Loss**: ${overall_gain:.2f} ({overall_percent:+.2f}%)"
    )
    await interaction.response.send_message(message, ephemeral=True)

# --- SLASH COMMANDS END ---



@bot.event
async def on_ready():
    import asyncio
    async def sync_and_start():
        # --- GLOBAL SLASH COMMAND SYNC FOR ALL GUILDS ---
        try:
            await bot.tree.sync()
            print("Synced slash commands globally to all guilds.")
        except Exception as e:
            print(f"Global sync failed: {e}")
        apply_fd_interest.start()
        stock_tracking_loop.start()
        print(f"Bot is ready. Logged in as {bot.user}")
    asyncio.create_task(sync_and_start())

bot.run(TOKEN)

