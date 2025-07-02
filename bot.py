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

cred = credentials.Certificate("firebaseshit.json")  
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"  
})

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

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

    # If no data exists or it's missing required fields, initialize them
    default_data = {
        "wallet": 0,
        "bank": 0,
        "fd": 0,
        "fd_timestamp": None,
        "last_salary_time": None,
        "stocks": {},
        "bank_interest_timestamp": None,
        "streak": 0
    }

    if not user_data:
        user_data = default_data
    else:
        # Ensure all keys exist
        for key, value in default_data.items():
            if key not in user_data:
                user_data[key] = value

    user_ref.set(user_data)  # Ensure data is saved with complete structure
    return user_data

def update_user_data(user_id, user_data):
    ref = db.reference(f'users/{user_id}')
    ref.set(user_data)

def load_data():
    return db.reference('users').get() or {}

def save_data(data):
    db.reference('users').set(data)



@bot.command()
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
        if now - last_time <= timedelta(hours=15):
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


@bot.command()
async def balance(ctx):
    user_id = ctx.author.id
    data = get_user_data(user_id)

    wallet = data.get("wallet", 0.0)
    bank = data.get("bank", 0.0)
    fd = data.get("fd", 0.0)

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
        f"📈 Fixed Deposit: ${fd:.2f}\n"
        f"📊 Stocks:\n{stocks_info}"
    )

    await ctx.send(message)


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
    
@bot.command()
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
            if now - last_time <= timedelta(hours=15):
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
        fd = data.get("fd", 0.0)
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
            f"📈 Fixed Deposit: ${fd:.2f}\n"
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
@app_commands.describe(amount="Amount to deposit in FD")
async def deposit_fd_slash(interaction: discord.Interaction, amount: float):
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
        return
    data['wallet'] -= amount
    data['fd'] += amount
    data['fd_timestamp'] = datetime.utcnow().isoformat()
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Deposited ${amount} into FD.", ephemeral=True)

@bot.tree.command(name="withdraw_fd", description="Withdraw all money from fixed deposit to wallet")
async def withdraw_fd_slash(interaction: discord.Interaction):
    data = get_user_data(interaction.user.id)
    if data['fd'] <= 0:
        await interaction.response.send_message("You have no money in FD.", ephemeral=True)
        return
    amount = data['fd']
    data['wallet'] += amount
    data['fd'] = 0
    data['fd_timestamp'] = None
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Withdrew ${amount:.2f} from FD.", ephemeral=True)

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
        user_id = str(member.id)
        if user_id in data:
            user_data = data[user_id]
            net = user_data['wallet'] + user_data['bank'] + user_data['fd'] + sum(user_data['stocks'].values())
            rankings.append((member.display_name, net))
    if not rankings:
        await interaction.response.send_message("No data available yet.", ephemeral=True)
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
        # Clear and re-sync global slash commands to help with Discord cache issues
        await bot.tree.clear_commands(guild=None)
        await bot.tree.sync()
        print("Cleared and synced global slash commands.")
        apply_fd_interest.start()
        stock_tracking_loop.start()
        print(f"Bot is ready. Logged in as {bot.user}")
    asyncio.create_task(sync_and_start())

bot.run(TOKEN)
