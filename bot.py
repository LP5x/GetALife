# --- ADMIN COMMANDS FOR Affan (Your friendly neighbourhood celestial) ---
ADMIN_ID = "727786733500104715"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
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
intents.members = True  # Enable member intent for serverleaderboard
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# --- ADMIN SLASH COMMANDS ---
# Simple admin check function using only user IDs

def is_admin(interaction: discord.Interaction):
    return str(interaction.user.id) in ADMIN_IDS

# Utility function to parse amounts with k, m, b, t suffixes
def parse_amount(amount_str):
    """
    Parse amount string with k, m, b, t suffixes.
    Examples: "5k" -> 5000, "2.5m" -> 2500000, "1b" -> 1000000000
    """
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
    
    amount_str = str(amount_str).lower().strip()
    
    # Handle empty string
    if not amount_str:
        raise ValueError("Amount cannot be empty")
    
    # Remove any commas
    amount_str = amount_str.replace(',', '')
    
    # Define multipliers
    multipliers = {
        'k': 1_000,
        'm': 1_000_000, 
        'b': 1_000_000_000,
        't': 1_000_000_000_000
    }
    
    # Check if string ends with a suffix
    if len(amount_str) > 1 and amount_str[-1] in multipliers:
        suffix = amount_str[-1]
        number_part = amount_str[:-1]
        
        # Check if number part is empty (e.g., just "k")
        if not number_part:
            raise ValueError(f"Invalid amount format: {amount_str}")
            
        try:
            base_amount = float(number_part)
            if base_amount < 0:
                raise ValueError("Amount cannot be negative")
            return base_amount * multipliers[suffix]
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")
    else:
        # No suffix, just parse as regular number
        try:
            result = float(amount_str)
            if result < 0:
                raise ValueError("Amount cannot be negative")
            return result
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")

@bot.tree.command(name="give_money", description="[Admin] Give money to any user (wallet)")
@app_commands.describe(user="User to give money to", amount="Amount to give")
async def give_money_slash(interaction: discord.Interaction, user: discord.User, amount: float):
    if not is_admin(interaction):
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
    

@bot.command(name="leaderboard", aliases=["ldb"])
async def leaderboard(ctx):
    """Classic prefix version of the global leaderboard"""
    await send_global_leaderboard(ctx=ctx, show_buttons=True)
    
@bot.tree.command(name="leaderboard", description="Show the global net worth leaderboard.")
async def leaderboard_slash(interaction: discord.Interaction):
    """Slash command version of the global leaderboard"""
    await interaction.response.defer()
    await send_global_leaderboard(interaction=interaction, show_buttons=True)

async def send_global_leaderboard(ctx=None, interaction=None, show_buttons=False):
    """
    Show the global leaderboard of top users by net worth.
    Can be called from both classic commands (ctx) and slash commands (interaction).
    """
    data = db.reference('users').get() or {}
    rankings = []

    for user_id, user_data in data.items():
        try:
            user_id_int = int(user_id)

            if ctx:
                user = ctx.guild.get_member(user_id_int) or await bot.fetch_user(user_id_int)
            else:
                user = interaction.guild.get_member(user_id_int) or await bot.fetch_user(user_id_int)

            if user.bot:
                continue

            wallet = user_data.get("wallet", 0)
            bank = user_data.get("bank", 0)
            fd_value = sum(fd.get("amount", 0) for fd in user_data.get("fds", []) if not fd.get("isWithdrawn", False))
            stock_value = sum(stock.get("invested", 0) for stock in user_data.get("stocks", {}).values())

            net_worth = wallet + bank + fd_value + stock_value
            if net_worth > 0:
                rankings.append((user.name, net_worth))
        except Exception:
            continue  # Skip any broken entries

    if not rankings:
        msg = "🚫 No users have financial data yet. Use `/salary` or `!salary` to begin!"
        if interaction:
            await interaction.followup.send(msg)
        else:
            await ctx.send(msg)
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title="🌐 Global Leaderboard",
        description="Top 10 users ranked by total net worth (Wallet + Bank + FDs + Stocks)",
        color=discord.Color.gold()
    )

    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(
            name=f"#{i} • {name}",
            value=f"**Net Worth:** `${net:,.2f}`",
            inline=False
        )

    embed.set_footer(text="Get rich or try again 💸 • Use buttons below to navigate")
    embed.timestamp = datetime.utcnow()

    view = LeaderboardView(is_global=True) if show_buttons else None
    
    if interaction:
        if view:
            await interaction.followup.send(embed=embed, view=view)
        else:
            await interaction.followup.send(embed=embed)
    else:
        if view:
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send(embed=embed)

@bot.command(name="serverleaderboard", aliases=["sldb"])
async def server_leaderboard(ctx):
    await send_server_filtered_leaderboard(
        guild=ctx.guild,
        send=ctx.send,
        show_buttons=True
    )
@bot.tree.command(name="serverleaderboard", description="Show this server's leaderboard by net worth.")
async def server_leaderboard_slash(interaction: discord.Interaction):
    await interaction.response.defer()
    await send_server_filtered_leaderboard(
        guild=interaction.guild,
        send=interaction.followup.send,
        show_buttons=True
    )
async def send_server_filtered_leaderboard(guild, send, show_buttons=False):
    """
    Displays a per-server leaderboard by checking only the users who are in the current server,
    using the global 'users' Firebase structure.
    """
    data = db.reference("users").get() or {}
    rankings = []

    # Collect server member IDs
    member_ids = {str(member.id): member for member in guild.members if not member.bot}

    for user_id, user_data in data.items():
        if user_id not in member_ids:
            continue  # Skip if not in this server

        member = member_ids[user_id]

        wallet = user_data.get("wallet", 0)
        bank = user_data.get("bank", 0)
        fd_value = sum(fd.get("amount", 0) for fd in user_data.get("fds", []) if not fd.get("isWithdrawn", False))
        stock_value = sum(stock.get("invested", 0) for stock in user_data.get("stocks", {}).values())
        net = wallet + bank + fd_value + stock_value

        if net > 0:
            rankings.append((member.display_name, net))

    if not rankings:
        await send("🚫 No users in this server have financial data. Use `/salary` or `!salary` to begin.")
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title=f"🏛️ Server Leaderboard: {guild.name}",
        description="Top 10 members in this server (Wallet + Bank + FDs + Stocks)",
        color=discord.Color.blurple()
    )

    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(
            name=f"#{i} • {name}",
            value=f"**Net Worth:** `${net:,.2f}`",
            inline=False
        )

    embed.set_footer(text="Only includes users in this server • Use buttons below to navigate")
    embed.timestamp = datetime.utcnow()

    view = LeaderboardView(is_global=False, guild=guild) if show_buttons else None
    
    if view:
        await send(embed=embed, view=view)
    else:
        await send(embed=embed)

@bot.tree.command(name="give_stock", description="[Admin] Give stock investment to any user")
@app_commands.describe(user="User to give stock to", symbol="Stock symbol", amount="Amount to invest in the stock")
async def give_stock_slash(interaction: discord.Interaction, user: discord.User, symbol: str, amount: float):
    if not is_admin(interaction):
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
# Help Command Pagination View
class HelpView(ui.View):
    def __init__(self, user_id, is_admin=False):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.is_admin = is_admin
        self.current_page = 0
        self.max_pages = 5 if is_admin else 4
    
    def get_embed(self, page: int):
        embeds = [
            # Page 0: Basic Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Basic Commands",
                description="Essential commands to get started with the bot",
                color=discord.Color.blue()
            ).add_field(
                name="💵 Basic Commands",
                value=(
                    "`!salary` or `!sal` - Claim your salary (12h cooldown, streak bonus)\n"
                    "`!balance` or `!bal` - Show your complete financial status\n"
                    "`!help` - Show this help menu"
                ),
                inline=False
            ).add_field(
                name="💡 Tips",
                value=(
                    "• Maintain salary streaks by claiming within 24 hours\n"
                    "• Use interactive buttons for quick actions\n"
                    "• All commands support k/m/b/t suffixes (e.g., 5k = 5,000)"
                ),
                inline=False
            ),
            
            # Page 1: Banking Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Banking Commands",
                description="Manage your money with banking features",
                color=discord.Color.green()
            ).add_field(
                name="🏦 Banking Commands",
                value=(
                    "`!deposit_bank` or `!dbk <amount>` - Deposit money to bank\n"
                    "`!withdraw_bank` or `!wbk <amount>` - Withdraw money from bank\n"
                    "💡 Use k/m/b/t suffixes: `!dbk 5k` = $5,000"
                ),
                inline=False
            ).add_field(
                name="📈 Fixed Deposit Commands",
                value=(
                    "`!deposit_fd` or `!dfd <amount> [duration]` - Create FD (7-365 days)\n"
                    "`!withdraw_fd` or `!wfd [fd_number]` - Withdraw specific FD\n"
                    "`!fd_status` or `!fds` - Check detailed FD status\n"
                    "💡 Use k/m/b/t suffixes: `!dfd 10k 30` = $10,000 for 30 days"
                ),
                inline=False
            ).add_field(
                name="📊 Interest Rates",
                value=(
                    "• **< 30 days:** 5% per day\n"
                    "• **30-59 days:** 7% per day\n"
                    "• **60+ days:** 10% per day\n"
                    "• **Bank:** 1% per day"
                ),
                inline=False
            ),
            
            # Page 2: Stock Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Stock Trading",
                description="Real-time stock trading with live market data",
                color=discord.Color.gold()
            ).add_field(
                name="📊 Stock Commands",
                value=(
                    "`!stock <symbol>` - Get current stock price\n"
                    "`!invest` or `!inv <symbol> <amount>` - Invest in stocks\n"
                    "`!sell <symbol> <shares>` - Sell stock shares\n"
                    "`!portfolio` or `!pf` - View your portfolio\n"
                    "`!track_stock <symbol>` - Track stock in channel\n"
                    "💡 Use k/m/b/t suffixes: `!inv AAPL 2.5k` = $2,500"
                ),
                inline=False
            ).add_field(
                name="📈 Popular Stocks",
                value=(
                    "**Tech:** AAPL, GOOGL, MSFT, TSLA, NVDA\n"
                    "**Finance:** JPM, BAC, WFC, GS\n"
                    "**Other:** SPY, QQQ, AMZN, META"
                ),
                inline=False
            ).add_field(
                name="⚡ Interactive Features",
                value=(
                    "• Use buttons for quick buy/sell actions\n"
                    "• Real-time price updates and tracking\n"
                    "• Detailed portfolio analysis"
                ),
                inline=False
            ),
            
            # Page 3: Social Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Social & Slash Commands",
                description="Compete with others and use modern slash commands",
                color=discord.Color.purple()
            ).add_field(
                name="🏆 Social Commands",
                value=(
                    "`!leaderboard` or `!ldb` - Show the global net worth leaderboard\n"
                    "`!serverleaderboard` or `!sldb` - Show the server net worth leaderboard\n"
                    "💡 Use buttons to switch between global and server views"
                ),
                inline=False
            ).add_field(
                name="⚡ Slash Commands",
                value=(
                    "All commands also available as `/command`\n"
                    "Type `/` to see the full list with descriptions and options!\n"
                    "**Benefits:** Auto-completion, better UI, ephemeral responses"
                ),
                inline=False
            ).add_field(
                name="🔄 Interactive Features",
                value=(
                    "• Navigation buttons on leaderboards\n"
                    "• Refresh buttons on all data displays\n"
                    "• Quick action modals for investments\n"
                    "• Real-time data updates"
                ),
                inline=False
            )
        ]
        
        # Page 4: Admin Commands (only if admin)
        if self.is_admin:
            embeds.append(
                discord.Embed(
                    title="💰 GetAlife Bot Help - Admin Commands",
                    description="Administrative commands for bot management",
                    color=discord.Color.red()
                ).add_field(
                    name="🔧 Admin Commands",
                    value=(
                        "`!give_money <user> <amount>` - Give money to user (wallet)\n"
                        "`!give_stock <user> <symbol> <amount>` - Give stock investment to user\n"
                        "`/give_money` - Slash version of give money\n"
                        "`/give_stock` - Slash version of give stock"
                    ),
                    inline=False
                ).add_field(
                    name="⚠️ Admin Notes",
                    value=(
                        "• Admin commands are restricted to authorized users only\n"
                        "• Use with caution as they directly modify user data\n"
                        "• Both prefix and slash versions available"
                    ),
                    inline=False
                )
            )
        
        embed = embeds[page]
        embed.set_footer(text=f"Page {page + 1}/{len(embeds)} • Use arrows to navigate")
        embed.timestamp = datetime.utcnow()
        return embed
    
    @ui.button(emoji='⬅️', style=discord.ButtonStyle.secondary, row=0)
    async def previous_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        if self.current_page > 0:
            self.current_page -= 1
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("You're already on the first page!", ephemeral=True)
    
    @ui.button(emoji='🏠', style=discord.ButtonStyle.primary, row=0)
    async def home_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        self.current_page = 0
        embed = self.get_embed(self.current_page)
        await interaction.response.edit_message(embed=embed, view=self)
    
    @ui.button(emoji='➡️', style=discord.ButtonStyle.secondary, row=0)
    async def next_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        if self.current_page < self.max_pages - 1:
            self.current_page += 1
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("You're already on the last page!", ephemeral=True)
    
    @ui.button(label='Close', emoji='❌', style=discord.ButtonStyle.danger, row=1)
    async def close_help(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="Help Menu Closed",
            description="Thank you for using GetAlife Bot! Use `!help` anytime to reopen this menu.",
            color=discord.Color.gray()
        )
        await interaction.response.edit_message(embed=embed, view=None)

# Custom help command with pagination
@bot.command(name="help")
async def help_command(ctx):
    is_admin = str(ctx.author.id) in ADMIN_IDS
    view = HelpView(ctx.author.id, is_admin)
    embed = view.get_embed(0)
    await ctx.send(embed=embed, view=view)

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
            data['streak'] = 1  # Reset to 1 (current claim)
    else:
        data['streak'] = 1  # First time claiming

    base_salary = 1000
    bonus = data['streak'] * 50
    total = base_salary + bonus
    data['wallet'] += total
    data['last_salary_time'] = now.isoformat()
    update_user_data(user_id, data)
    await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")


# Discord v2 UI Components
class BalanceView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)  # 5 minute timeout
        self.user_id = user_id

    # First row - Banking actions
    @ui.button(label='💵 Quick Deposit', style=discord.ButtonStyle.green, emoji='🏦', row=0)
    async def quick_deposit(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickDepositModal())

    @ui.button(label='💸 Quick Withdraw', style=discord.ButtonStyle.red, emoji='💰', row=0)
    async def quick_withdraw(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickWithdrawModal())

    # Second row - Investment and FD actions
    @ui.button(label='📊 Portfolio', style=discord.ButtonStyle.blurple, emoji='📈', row=1)
    async def view_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if not data["stocks"]:
            await interaction.response.send_message("You don't own any stocks yet! Use `/invest` to get started.", ephemeral=True)
            return
        
        # Create and show portfolio embed
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    @ui.button(label='📈 View FDs', style=discord.ButtonStyle.secondary, emoji='💰', row=1)
    async def view_fds(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        # Show detailed FD status (same as !fds command)
        embed = await create_fd_status_embed(interaction.user.id)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @ui.button(label='🔄 Refresh Balance', style=discord.ButtonStyle.gray, emoji='♻️', row=1)
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

# Leaderboard Navigation View
class LeaderboardView(ui.View):
    def __init__(self, is_global=True, guild=None):
        super().__init__(timeout=300)
        self.is_global = is_global
        self.guild = guild

    @ui.button(label='🌐 Global Leaderboard', style=discord.ButtonStyle.blurple, emoji='🌍', row=0)
    async def switch_to_global(self, interaction: discord.Interaction, button: ui.Button):
        if self.is_global:
            await interaction.response.send_message("You're already viewing the global leaderboard!", ephemeral=True)
            return
        await interaction.response.defer()
        await send_global_leaderboard(interaction=interaction, show_buttons=True)

    @ui.button(label='🏛️ Server Leaderboard', style=discord.ButtonStyle.green, emoji='🏠', row=0)
    async def switch_to_server(self, interaction: discord.Interaction, button: ui.Button):
        if not self.is_global:
            await interaction.response.send_message("You're already viewing the server leaderboard!", ephemeral=True)
            return
        await interaction.response.defer()
        await send_server_filtered_leaderboard(
            guild=interaction.guild,
            send=interaction.followup.send,
            show_buttons=True
        )

    @ui.button(label='🔄 Refresh', style=discord.ButtonStyle.gray, emoji='♻️', row=0)
    async def refresh_leaderboard(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer()
        if self.is_global:
            await send_global_leaderboard(interaction=interaction, show_buttons=True)
        else:
            await send_server_filtered_leaderboard(
                guild=interaction.guild,
                send=interaction.followup.send,
                show_buttons=True
            )

# --- Helper for FD status embed (fixes missing function) ---
async def create_fd_status_embed(user_id):
    data = get_user_data(user_id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    embed = discord.Embed(
        title="📈 Your Fixed Deposits",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue() if active_fds else discord.Color.orange()
    )
    if not active_fds:
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!deposit_fd <amount> [duration]` or `!dfd <amount> [duration]` to create your first FD!",
            inline=False
        )
        return embed
    now = datetime.utcnow()
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        try:
            mature_time = datetime.fromisoformat(mature_str)
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            expected_payout = amount * ((1 + rate) ** duration)
            if now >= mature_time:
                status = "✅ Matured!"
            else:
                status = f"🕒 {days_left}d {hours_left}h left"
            embed.add_field(
                name=f"FD #{i+1}",
                value=(
                    f"💰 **Principal:** ${amount:,.2f}\n"
                    f"📅 **Duration:** {duration} days\n"
                    f"📈 **Rate:** {rate*100:.1f}%/day\n"
                    f"🎯 **Expected Payout:** ${expected_payout:,.2f}\n"
                    f"🕰️ **Status:** {status}"
                ),
                inline=True
            )
        except Exception:
            embed.add_field(
                name=f"FD #{i+1} (Legacy)",
                value=f"⚠️ **Amount:** ${amount:,.2f}\n**Status:** Legacy FD - details unavailable",
                inline=True
            )
        return embed

class StockInvestmentView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh Investments', style=discord.ButtonStyle.gray, emoji='♻️', row=0)
    async def refresh_investments(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈', row=0)
    async def quick_invest(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊', row=0)
    async def quick_sell(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        data = get_user_data(interaction.user.id)
        if not data.get('stocks'):
            await interaction.response.send_message("You don't own any stocks to sell!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='🔍 Stock Lookup', style=discord.ButtonStyle.blurple, emoji='📉', row=0)
    async def stock_lookup(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(StockLookupModal())

class QuickDepositModal(ui.Modal, title='Quick Bank Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 5k, 2.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            deposit_amount = parse_amount(self.amount.value)
            if deposit_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < deposit_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            data['wallet'] -= deposit_amount
            data['bank'] += deposit_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully deposited ${deposit_amount:,.2f} to your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)

class QuickWithdrawModal(ui.Modal, title='Quick Bank Withdrawal'):
    amount = ui.TextInput(label='Amount to Withdraw', placeholder='Enter amount (e.g., 500, 2k, 1.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            withdraw_amount = parse_amount(self.amount.value)
            if withdraw_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['bank'] < withdraw_amount:
                await interaction.response.send_message(f"Insufficient bank balance! You have ${data['bank']:,.2f}", ephemeral=True)
                return
            
            data['bank'] -= withdraw_amount
            data['wallet'] += withdraw_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully withdrew ${withdraw_amount:,.2f} from your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)

def create_balance_embed_and_view(user_id):
    data = get_user_data(user_id)
    wallet = data.get("wallet", 0.0)
    bank = data.get("bank", 0.0)
    fds = data.get("fds", [])

    # Calculate total FD value
    total_fd_value = 0
    active_fds = 0
    matured_fds = 0
    now = datetime.utcnow()
    
    for fd in fds:
        if not fd.get("isWithdrawn", False):
            active_fds += 1
            amount = fd.get("amount", 0)
            total_fd_value += amount
            
            mature_str = fd.get("matureTime")
            if mature_str:
                try:
                    mature_time = datetime.fromisoformat(mature_str)
                    if now >= mature_time:
                        matured_fds += 1
                except:
                    pass

    # Calculate total stock investment
    total_stock_investment = 0
    stock_count = 0
    if data.get('stocks'):
        for symbol, info in data['stocks'].items():
            total_stock_investment += info.get('invested', 0)
            stock_count += 1

    # Calculate net worth
    net_worth = wallet + bank + total_fd_value + total_stock_investment

    embed = discord.Embed(
        title="💰 Your Financial Dashboard",
        description=f"**Net Worth: ${net_worth:,.2f}**",
        color=discord.Color.green() if net_worth > 1000 else discord.Color.gold()
    )
    
    embed.add_field(
        name="💵 Liquid Assets",
        value=f"**Wallet:** ${wallet:,.2f}\n**Bank:** ${bank:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="📈 Fixed Deposits",
        value=f"**Active FDs:** {active_fds}\n**Total Value:** ${total_fd_value:,.2f}\n**Matured:** {matured_fds}",
        inline=True
    )
    
    embed.add_field(
        name="📊 Stock Portfolio",
        value=f"**Holdings:** {stock_count} stocks\n**Invested:** ${total_stock_investment:,.2f}",
        inline=True
    )
    
    embed.set_footer(text="Use the buttons below for quick actions • Data updates in real-time")
    embed.timestamp = datetime.utcnow()
    
    view = BalanceView(user_id)
    return embed, view

@bot.command(aliases=['bal'])
async def balance(ctx):
    embed, view = create_balance_embed_and_view(ctx.author.id)
    if view:
        await ctx.send(embed=embed, view=view)
    else:
        await ctx.send(embed=embed)


@bot.command(aliases=['dbk'])
async def deposit_bank(ctx, amount):
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
        return
    
    data = get_user_data(ctx.author.id)
    if data['wallet'] < parsed_amount:
        await ctx.send(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}")
        return
    data['wallet'] -= parsed_amount
    data['bank'] += parsed_amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Deposited ${parsed_amount:,.2f} into bank.")

@bot.command(aliases=['wbk'])
async def withdraw_bank(ctx, amount):
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
        return
    
    data = get_user_data(ctx.author.id)
    if data['bank'] < parsed_amount:
        await ctx.send(f"Insufficient bank balance. You have ${data['bank']:,.2f}")
        return
    data['bank'] -= parsed_amount
    data['wallet'] += parsed_amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Withdrew ${parsed_amount:,.2f} from bank to wallet.")


@bot.command(aliases=['dfd'])
async def deposit_fd(ctx, amount, duration: int = 7):
    """
    Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
    Usage: !deposit_fd <amount> [duration]
    """
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
        return
    
    data = get_user_data(ctx.author.id)
    if data['wallet'] < parsed_amount:
        await ctx.send(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}")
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
        "amount": parsed_amount,
        "interestRate": rate,
        "duration": duration,
        "startTime": now.isoformat(),
        "matureTime": mature_time.isoformat(),
        "isWithdrawn": False
    }
    data['wallet'] -= parsed_amount
    data.setdefault("fds", []).append(fd_obj)
    update_user_data(ctx.author.id, data)
    await ctx.send(f"FD created: ${parsed_amount:,.2f} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.")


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
# FD Management UI Components
class FDManagementView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='💰 Create New FD', style=discord.ButtonStyle.green, emoji='🏦')
    async def create_fd(self, interaction: discord.Interaction, _: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        await interaction.response.send_modal(CreateFDModal())

    @ui.button(label='🔄 Refresh FDs', style=discord.ButtonStyle.gray, emoji='♻️', row=2)
    async def refresh_fds(self, interaction: discord.Interaction, _: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        embed, view = create_fd_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @ui.select(placeholder="Select an FD to withdraw...", min_values=1, max_values=1)
    async def select_fd_to_withdraw(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        
        fd_index = int(select.values[0])
        data = get_user_data(interaction.user.id)
        success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
        
        if not success:
            await interaction.response.send_message(error_msg, ephemeral=True)
            return
            
        update_user_data(interaction.user.id, data)
        fd = fd_result["fd"]
        
        if fd_result["penalty_applied"]:
            msg = (
                f"⚠️ **Early Withdrawal Completed**\n"
                f"FD#{fd_index+1}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f}\n"
                f"Penalty Applied: -${fd_result['penalty_amount']:.2f} (20%)\n"
                f"💵 Amount added to wallet: ${fd_result['payout']:.2f}"
            )
        else:
            msg = (
                f"✅ **FD Withdrawal Completed**\n"
                f"FD#{fd_index+1}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f}\n"
                f"Duration: {fd['duration']}d @ {fd['interestRate']*100:.2f}%/day\n"
                f"💵 Amount added to wallet: ${fd_result['payout']:.2f}"
            )
        
        await interaction.response.send_message(msg, ephemeral=True)
        
        # Refresh the FD view
        embed, view = create_fd_embed_and_view(interaction.user.id)
        await interaction.edit_original_response(embed=embed, view=view)

class CreateFDModal(ui.Modal, title='Create Fixed Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 10k, 5m)', max_length=20)
    duration = ui.TextInput(label='Duration (days)', placeholder='Enter days (7-365, default: 7)', max_length=3, required=False)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            fd_amount = parse_amount(self.amount.value)
            fd_duration = int(self.duration.value) if self.duration.value else 7
            
            if fd_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            if fd_duration < 1 or fd_duration > 365:
                await interaction.response.send_message("Duration must be between 1 and 365 days!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < fd_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Interest rate by duration
            if fd_duration < 30:
                rate = 0.05
            elif fd_duration < 60:
                rate = 0.07
            else:
                rate = 0.10
            
            now = datetime.utcnow()
            mature_time = now + timedelta(days=fd_duration)
            fd_obj = {
                "amount": fd_amount,
                "interestRate": rate,
                "duration": fd_duration,
                "startTime": now.isoformat(),
                "matureTime": mature_time.isoformat(),
                "isWithdrawn": False
            }
            
            data['wallet'] -= fd_amount
            data.setdefault("fds", []).append(fd_obj)
            update_user_data(interaction.user.id, data)
            
            payout = fd_amount * ((1 + rate) ** fd_duration)
            await interaction.response.send_message(
                f"✅ **FD Created Successfully!**\n"
                f"💰 Amount: ${fd_amount:,.2f}\n"
                f"📅 Duration: {fd_duration} days\n"
                f"📈 Rate: {rate*100:.1f}% per day\n"
                f"🎯 Expected Payout: ${payout:,.2f}\n"
                f"🗓️ Matures: {mature_time.strftime('%Y-%m-%d %H:%M UTC')}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter valid numbers!", ephemeral=True)

def create_fd_embed_and_view(user_id):
    data = get_user_data(user_id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    
    embed = discord.Embed(
        title="📈 Fixed Deposit Management",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue()
    )
    
    if not active_fds:
        embed.add_field(
            name="🚨 No Active FDs",
            value="You don't have any active Fixed Deposits.\nUse the button below to create your first FD!",
            inline=False
        )
        view = FDManagementView(user_id)
        return embed, view
    
    now = datetime.utcnow()
    total_invested = 0
    total_matured_value = 0
    matured_count = 0
    
    fd_details = []
    select_options = []
    
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        
        total_invested += amount
        
        try:
            mature_time = datetime.fromisoformat(mature_str)
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            
            if now >= mature_time:
                status = "✅ **MATURED**"
                matured_count += 1
                payout = amount * ((1 + rate) ** duration)
                total_matured_value += payout
            else:
                status = f"🕒 {days_left}d {hours_left}h left"
                payout = amount * ((1 + rate) ** duration)
            
            fd_details.append(
                f"**FD #{i+1}** - ${amount:,.2f}\n"
                f"📅 {duration}d @ {rate*100:.1f}%/d\n"
                f"{status}\n"
                f"🎯 Payout: ${payout:,.2f}"
            )
            
            # Add to select menu (max 25 options)
            if len(select_options) < 25:
                fd_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
                select_options.append(
                    discord.SelectOption(
                        label=f"FD #{i+1} - ${amount:,.0f}",
                        description=f"{duration}d @ {rate*100:.1f}%/d | {status.replace('**', '').replace('✅ ', '').replace('🕒 ', '')}",
                        value=str(fd_index),
                        emoji="✅" if now >= mature_time else "🕒"
                    )
                )
                
        except Exception:
            fd_details.append(f"**FD #{i+1}** - ${amount:,.2f} (Legacy FD)")
    
    # Add FD details to embed (split into multiple fields if needed)
    for i in range(0, len(fd_details), 3):
        field_value = "\n\n".join(fd_details[i:i+3])
        embed.add_field(
            name=f"💼 Fixed Deposits {i+1}-{min(i+3, len(fd_details))}",
            value=field_value,
            inline=True
        )
    
    embed.add_field(
        name="📊 Summary",
        value=(
            f"**Total Invested:** ${total_invested:,.2f}\n"
            f"**Matured FDs:** {matured_count}\n"
            f"**Matured Value:** ${total_matured_value:,.2f}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Create new FDs or withdraw matured ones using the buttons below")
    
    view = FDManagementView(user_id)
    if select_options:
        view.select_fd_to_withdraw.options = select_options
    
    return embed, view

@bot.command(aliases=['wfd'])
async def withdraw_fd(ctx, fd_number: int = None):
    if fd_number is None:
        # Show interactive FD management panel
        embed, view = create_fd_embed_and_view(ctx.author.id)
        await ctx.send(embed=embed, view=view)
        return
    
    # Legacy support for direct FD number withdrawal
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    if not active_fds:
        await ctx.send("You have no active FDs.")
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
@bot.command(aliases=['fds'])
async def fd_status(ctx):
    """Show detailed status of all your Fixed Deposits"""
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    
    if not active_fds:
        embed = discord.Embed(
            title="📈 Your Fixed Deposits",
            description="You don't have any active Fixed Deposits.",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!deposit_fd <amount> [duration]` or `!dfd <amount> [duration]` to create your first FD!",
            inline=False
        )
        view = FDManagementView(ctx.author.id)
        await ctx.send(embed=embed, view=view)
        return
    
    embed = discord.Embed(
        title="📈 Your Fixed Deposits - Detailed Status",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue()
    )
    
    now = datetime.utcnow()
    total_invested = 0
    total_matured_value = 0
    matured_count = 0
    
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        start_str = fd.get("startTime")
        
        total_invested += amount
        
        try:
            mature_time = datetime.fromisoformat(mature_str)
            start_time = datetime.fromisoformat(start_str) if start_str else None
            
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            
            expected_payout = amount * ((1 + rate) ** duration)
            
            if now >= mature_time:
                status_emoji = "✅"
                status_text = "**MATURED - Ready to withdraw!**"
                matured_count += 1
                total_matured_value += expected_payout
            else:
                status_emoji = "🕒"
                if days_left > 0:
                    status_text = f"**{days_left} days, {hours_left} hours remaining**"
                else:
                    status_text = f"**{hours_left} hours remaining**"
            
            # Calculate progress
            if start_time:
                total_duration = (mature_time - start_time).total_seconds()
                elapsed = (now - start_time).total_seconds()
                progress = min(100, max(0, (elapsed / total_duration) * 100))
                progress_bar = create_progress_bar(progress)
            else:
                progress_bar = "Progress unavailable"
            
            # Find original FD index for withdrawal reference
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            
            fd_info = (
                f"{status_emoji} **FD #{original_index + 1}**\n"
                f"💰 **Principal:** ${amount:,.2f}\n"
                f"📅 **Duration:** {duration} days\n"
                f"📈 **Rate:** {rate*100:.1f}% per day\n"
                f"🎯 **Expected Payout:** ${expected_payout:,.2f}\n"
                f"📊 **Progress:** {progress_bar}\n"
                f"🕰️ **Status:** {status_text}\n"
                f"📝 **Withdraw Command:** `!wfd {original_index + 1}`"
            )
            
            embed.add_field(
                name=f"Fixed Deposit #{original_index + 1}",
                value=fd_info,
                inline=True
            )
            
        except Exception as e:
            # Handle legacy or corrupted FDs
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            embed.add_field(
                name=f"FD #{original_index + 1} (Legacy)",
                value=f"⚠️ **Amount:** ${amount:,.2f}\n**Status:** Legacy FD - details unavailable",
                inline=True
            )
    
    # Add summary
    embed.add_field(
        name="📋 Summary",
        value=(
            f"💰 **Total Invested:** ${total_invested:,.2f}\n"
            f"✅ **Matured FDs:** {matured_count}\n"
            f"💵 **Matured Value:** ${total_matured_value:,.2f}\n"
            f"🕒 **Active FDs:** {len(active_fds) - matured_count}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Use !wfd <number> to withdraw a specific FD • Use !dfd <amount> [days] to create new FDs")
    await ctx.send(embed=embed)

def create_progress_bar(percentage, length=10):
    """Create a visual progress bar"""
    filled = int(length * percentage / 100)
    bar = '█' * filled + '░' * (length - filled)
    return f"{bar} {percentage:.1f}%"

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

# Stock Investment UI Components
class StockInvestmentView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈')
    async def quick_invest(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊')
    async def quick_sell(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        data = get_user_data(interaction.user.id)
        if not data.get('stocks'):
            await interaction.response.send_message("You don't own any stocks to sell!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='🔍 Stock Lookup', style=discord.ButtonStyle.blurple, emoji='📉')
    async def stock_lookup(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(StockLookupModal())

class QuickInvestModal(ui.Modal, title='Quick Stock Investment'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL, GOOGL)', max_length=10)
    amount = ui.TextInput(label='Investment Amount', placeholder='Enter amount (e.g., 1000, 5k, 2.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            invest_symbol = self.symbol.value.upper().strip()
            invest_amount = parse_amount(self.amount.value)
            
            if invest_amount <= 0:
                await interaction.response.send_message("Investment amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < invest_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            url = f'https://finnhub.io/api/v1/quote?symbol={invest_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        if price:
                            shares = invest_amount / price
                            data['wallet'] -= invest_amount
                            if invest_symbol not in data['stocks']:
                                data['stocks'][invest_symbol] = {"invested": 0.0, "shares": 0.0}
                            data['stocks'][invest_symbol]['invested'] += invest_amount
                            data['stocks'][invest_symbol]['shares'] += shares
                            update_user_data(interaction.user.id, data)
                            
                            await interaction.response.send_message(
                                f"✅ **Investment Successful!**\n"
                                f"📊 Stock: {invest_symbol}\n"
                                f"💰 Invested: ${invest_amount:,.2f}\n"
                                f"📈 Price: ${price:.2f} per share\n"
                                f"💼 Shares: {shares:.4f}\n"
                                f"💵 Remaining Wallet: ${data['wallet']:,.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Invalid stock symbol: {invest_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except ValueError:
            await interaction.response.send_message("Please enter valid values!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

class QuickSellModal(ui.Modal, title='Quick Stock Sale'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL)', max_length=10)
    shares = ui.TextInput(label='Shares to Sell', placeholder='Enter number of shares or "all"', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            sell_symbol = self.symbol.value.upper().strip()
            data = get_user_data(interaction.user.id)
            
            if sell_symbol not in data.get('stocks', {}):
                await interaction.response.send_message(f"You don't own any {sell_symbol} stocks!", ephemeral=True)
                return
            
            stock_info = data['stocks'][sell_symbol]
            total_shares = stock_info['shares']
            
            if self.shares.value.lower().strip() == "all":
                sell_shares = total_shares
            else:
                sell_shares = float(self.shares.value)
            
            if sell_shares <= 0 or sell_shares > total_shares:
                await interaction.response.send_message(f"Invalid share amount! You own {total_shares:.4f} shares of {sell_symbol}", ephemeral=True)
                return
            
            url = f'https://finnhub.io/api/v1/quote?symbol={sell_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        if price:
                            proportion = sell_shares / total_shares
                            sale_value = sell_shares * price
                            invested_part = stock_info['invested'] * proportion
                            gain_loss = sale_value - invested_part
                            gain_percent = (gain_loss / invested_part * 100) if invested_part else 0
                            
                            data['wallet'] += sale_value
                            stock_info['shares'] -= sell_shares
                            stock_info['invested'] -= invested_part
                            
                            if stock_info['shares'] <= 0.0001:  # Essentially zero
                                del data['stocks'][sell_symbol]
                            
                            update_user_data(interaction.user.id, data)
                            
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            await interaction.response.send_message(
                                f"✅ **Sale Completed!**\n"
                                f"📊 Stock: {sell_symbol}\n"
                                f"💼 Shares Sold: {sell_shares:.4f}\n"
                                f"💰 Sale Price: ${price:.2f} per share\n"
                                f"💵 Sale Value: ${sale_value:,.2f}\n"
                                f"{gain_emoji} Gain/Loss: ${gain_loss:+,.2f} ({gain_percent:+.2f}%)\n"
                                f"💰 New Wallet Balance: ${data['wallet']:,.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Error getting price for {sell_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except ValueError:
            await interaction.response.send_message("Please enter valid values!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

class StockLookupModal(ui.Modal, title='Stock Price Lookup'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL, TSLA)', max_length=10)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            lookup_symbol = self.symbol.value.upper().strip()
            
            url = f'https://finnhub.io/api/v1/quote?symbol={lookup_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c')
                        high_price = result.get('h')
                        low_price = result.get('l')
                        open_price = result.get('o')
                        prev_close = result.get('pc')
                        
                        if current_price:
                            change = current_price - prev_close if prev_close else 0
                            change_percent = (change / prev_close * 100) if prev_close else 0
                            change_emoji = "📈" if change >= 0 else "📉"
                            
                            await interaction.response.send_message(
                                f"📉 **{lookup_symbol} Stock Information**\n"
                                f"💰 **Current Price:** ${current_price:.2f}\n"
                                f"{change_emoji} **Change:** ${change:+.2f} ({change_percent:+.2f}%)\n"
                                f"🔄 **Open:** ${open_price:.2f}\n"
                                f"📈 **High:** ${high_price:.2f}\n"
                                f"📉 **Low:** ${low_price:.2f}\n"
                                f"🔙 **Previous Close:** ${prev_close:.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Invalid stock symbol: {lookup_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

@bot.command(aliases=['inv'])
async def invest(ctx, symbol: str = None, amount: float = None):
    if symbol is None or amount is None:
        # Show interactive investment panel
        embed = discord.Embed(
            title="📊 Stock Investment Center",
            description="Invest in real stocks with live market data!",
            color=discord.Color.green()
        )
        
        data = get_user_data(ctx.author.id)
        wallet = data.get('wallet', 0)
        
        embed.add_field(
            name="💵 Available Funds",
            value=f"**Wallet Balance:** ${wallet:,.2f}",
            inline=True
        )
        
        if data.get('stocks'):
            portfolio_value = sum(info.get('invested', 0) for info in data['stocks'].values())
            embed.add_field(
                name="💼 Current Portfolio",
                value=f"**Stocks Owned:** {len(data['stocks'])}\n**Total Invested:** ${portfolio_value:,.2f}",
                inline=True
            )
        
        embed.add_field(
            name="📈 Quick Actions",
            value="Use the buttons below for quick stock operations!",
            inline=False
        )
        
        embed.set_footer(text="All prices are real-time from financial markets")
        
        view = StockInvestmentView(ctx.author.id)
        await ctx.send(embed=embed, view=view)
        return
    
    # Legacy command support with amount parsing
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
        return
    
    data = get_user_data(ctx.author.id)
    if data['wallet'] < parsed_amount:
        await ctx.send(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}")
        return

    url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data['wallet'] -= parsed_amount
                    symbol = symbol.upper()
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    data['stocks'][symbol]['invested'] += parsed_amount
                    data['stocks'][symbol]['shares'] += parsed_amount / price
                    update_user_data(ctx.author.id, data)
                    await ctx.send(f"Invested ${parsed_amount:,.2f} in {symbol} at ${price:.2f} per share.")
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


    
# Portfolio UI Components
class PortfolioView(ui.View):
    def __init__(self, user_id, stock_data):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.stock_data = stock_data

    @ui.button(label='🔄 Refresh Portfolio', style=discord.ButtonStyle.gray, emoji='♻️')
    async def refresh_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊')
    async def quick_sell_from_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈')
    async def quick_invest_from_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

    @ui.select(placeholder="Select a stock to view details...", min_values=1, max_values=1)
    async def select_stock_details(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        
        selected_symbol = select.values[0]
        stock_info = self.stock_data.get(selected_symbol)
        
        if not stock_info:
            await interaction.response.send_message("Stock data not found!", ephemeral=True)
            return
        
        # Fetch current price for detailed view
        try:
            url = f'https://finnhub.io/api/v1/quote?symbol={selected_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c')
                        high_price = result.get('h')
                        low_price = result.get('l')
                        open_price = result.get('o')
                        prev_close = result.get('pc')
                        
                        if current_price:
                            shares = stock_info['shares']
                            invested = stock_info['invested']
                            current_value = shares * current_price
                            gain_loss = current_value - invested
                            gain_percent = (gain_loss / invested * 100) if invested else 0
                            avg_cost = invested / shares if shares else 0
                            
                            change = current_price - prev_close if prev_close else 0
                            change_percent = (change / prev_close * 100) if prev_close else 0
                            change_emoji = "📈" if change >= 0 else "📉"
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            
                            detail_msg = (
                                f"📊 **{selected_symbol} - Detailed View**\n\n"
                                f"💼 **Your Position:**\n"
                                f"• Shares Owned: {shares:.4f}\n"
                                f"• Total Invested: ${invested:,.2f}\n"
                                f"• Average Cost: ${avg_cost:.2f} per share\n"
                                f"• Current Value: ${current_value:,.2f}\n"
                                f"{gain_emoji} **Your P&L:** ${gain_loss:+,.2f} ({gain_percent:+.2f}%)\n\n"
                                f"📉 **Market Data:**\n"
                                f"• Current Price: ${current_price:.2f}\n"
                                f"{change_emoji} Daily Change: ${change:+.2f} ({change_percent:+.2f}%)\n"
                                f"• Day High: ${high_price:.2f}\n"
                                f"• Day Low: ${low_price:.2f}\n"
                                f"• Open: ${open_price:.2f}\n"
                                f"• Previous Close: ${prev_close:.2f}"
                            )
                            
                            await interaction.response.send_message(detail_msg, ephemeral=True)
                        else:
                            await interaction.response.send_message(f"Unable to fetch current data for {selected_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching market data", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("Error processing stock details", ephemeral=True)

async def create_portfolio_embed_and_view(user_id):
    data = get_user_data(user_id)
    
    if not data.get("stocks"):
        embed = discord.Embed(
            title="📊 Your Portfolio",
            description="You don't own any stocks yet!",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!invest` or `/invest` to start building your portfolio!",
            inline=False
        )
        view = PortfolioView(user_id, {})
        return embed, view
    
    embed = discord.Embed(
        title="📊 Your Stock Portfolio",
        description="Real-time portfolio performance",
        color=discord.Color.blue()
    )
    
    total_current_value = 0
    total_invested = 0
    stock_details = []
    select_options = []
    successful_stocks = {}
    
    async with aiohttp.ClientSession() as session:
        for symbol, info in data["stocks"].items():
            shares = info.get('shares', 0)
            invested = info.get('invested', 0)
            
            try:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        prev_close = result.get('pc')
                        
                        if price:
                            current_value = shares * price
                            gain_loss = current_value - invested
                            gain_loss_percent = (gain_loss / invested) * 100 if invested else 0
                            
                            daily_change = price - prev_close if prev_close else 0
                            daily_change_percent = (daily_change / prev_close * 100) if prev_close else 0
                            
                            total_current_value += current_value
                            total_invested += invested
                            
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            daily_emoji = "📈" if daily_change >= 0 else "📉"
                            
                            stock_details.append(
                                f"**{symbol.upper()}** - ${price:.2f} {daily_emoji}\n"
                                f"💼 {shares:.4f} shares\n"
                                f"💰 Value: ${current_value:,.2f}\n"
                                f"{gain_emoji} P&L: ${gain_loss:+,.2f} ({gain_loss_percent:+.2f}%)"
                            )
                            
                            # Add to select menu
                            if len(select_options) < 25:
                                select_options.append(
                                    discord.SelectOption(
                                        label=f"{symbol.upper()} - ${price:.2f}",
                                        description=f"{shares:.2f} shares | P&L: {gain_loss_percent:+.1f}%",
                                        value=symbol,
                                        emoji=gain_emoji
                                    )
                                )
                            
                            successful_stocks[symbol] = {
                                'shares': shares,
                                'invested': invested,
                                'current_price': price,
                                'current_value': current_value,
                                'gain_loss': gain_loss,
                                'gain_percent': gain_loss_percent
                            }
                            
            except Exception:
                # Skip stocks that couldn't be processed
                continue
    
    if not stock_details:
        embed.add_field(
            name="⚠️ Portfolio Error",
            value="Unable to fetch current market data. Please try again later.",
            inline=False
        )
        view = PortfolioView(user_id, {})
        return embed, view
    
    # Add stock details to embed (max 3 per field)
    for i in range(0, len(stock_details), 3):
        field_value = "\n\n".join(stock_details[i:i+3])
        embed.add_field(
            name=f"💼 Holdings {i//3 + 1}",
            value=field_value,
            inline=True
        )
    
    # Portfolio summary
    overall_gain = total_current_value - total_invested
    overall_percent = (overall_gain / total_invested) * 100 if total_invested else 0
    summary_emoji = "📈" if overall_gain >= 0 else "📉"
    
    embed.add_field(
        name="📋 Portfolio Summary",
        value=(
            f"💰 **Total Invested:** ${total_invested:,.2f}\n"
            f"💵 **Current Value:** ${total_current_value:,.2f}\n"
            f"{summary_emoji} **Overall P&L:** ${overall_gain:+,.2f} ({overall_percent:+.2f}%)\n"
            f"📉 **Stocks Owned:** {len(successful_stocks)}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Select a stock from the menu below for detailed analysis")
    embed.timestamp = datetime.utcnow()
    
    # Create view with buttons and select menu
    view = PortfolioView(user_id, successful_stocks)
    if select_options:
        view.select_stock_details.options = select_options
    else:
        view.remove_item(view.select_stock_details)
    
    return embed, view

@bot.command(aliases=['pf'])
async def portfolio(ctx):
    embed, view = await create_portfolio_embed_and_view(ctx.author.id)
    if view:
        await ctx.send(embed=embed, view=view)
    else:
        await ctx.send(embed=embed)

    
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
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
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
