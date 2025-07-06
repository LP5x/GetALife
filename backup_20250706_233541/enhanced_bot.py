"""
Enhanced GetAlife Discord Bot - All-in-One Brain & Heart
Organizes:
 1. Initialization  2. Utilities  3. Data Management  4. Events
 5. Slash Commands  6. Background Tasks  7. Aliases  8. Classic Cmds  9. Launch
"""
# === 1. Initialization & Configuration ===
import os, sys, json, random, asyncio
from datetime import datetime, timedelta
import discord
from discord.ext import commands, tasks
from discord import app_commands
import aiohttp
from dotenv import load_dotenv
# Setup environment and Firebase
load_dotenv()
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
FINNHUB_API_KEY    = os.getenv("FINNHUB_API_KEY")
NEWS_API_KEY       = os.getenv("NEWS_API_KEY")
import firebase_admin
from firebase_admin import credentials, db
cred = credentials.Certificate("firebaseshit.json")
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        "databaseURL": "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"
    })
# Discord Bot Setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot('!', intents=intents, help_command=None)
ADMIN_IDS = ["727786733500104715", "767963902649958400"]
# Feature Dynamic Import
sys.path.append('features')
try:
    from features.stock_news import setup_stock_news_commands
    from features.premium_economy import setup_premium_economy
    from features.enhanced_games import setup_enhanced_games
    from missing_commands_fix import setup_missing_commands
    from additional_commands import setup_additional_commands
    from command_fixes import setup_command_fixes
    from leaderboard_achievement_fix import setup_leaderboard_achievement_fix
except ImportError as e:
    print(f"❌ Error importing features: {e}")

# === 2. Utility Functions ===
def is_admin(interaction):
    return str(interaction.user.id) in ADMIN_IDS

def parse_amount(amount_str):
    multipliers = {'k': 1_000,'m': 1_000_000, 'b': 1_000_000_000,'t': 1_000_000_000_000}
    try:
        s = str(amount_str).lower().replace(',', '').strip()
        if not s: raise ValueError("Amount cannot be empty")
        if len(s)>1 and s[-1] in multipliers:
            val = float(s[:-1]);   mul = multipliers[s[-1]]
            if val<0: raise ValueError("Amount cannot be negative")
            return val*mul
        val = float(s)
        if val<0: raise ValueError("Amount cannot be negative")
        return val
    except: raise ValueError(f"Invalid amount format: {amount_str}")

def get_utc_now(): return datetime.utcnow()
def datetime_to_iso(dt): return dt.isoformat()
def parse_datetime_safe(s):
    try: return datetime.fromisoformat(s)
    except: return None
def calculate_time_difference(dt1, dt2): return dt2-dt1

# === 3. Data Management (Firebase) ===
def get_user_data(user_id):
    """Make sure user entries are fully upgraded on access."""
    ref = db.reference(f'users/{user_id}')
    data = ref.get()
    base = {
        "wallet":0,"bank":0,"fds":[],"last_salary_time":None,"stocks":{},"bank_interest_timestamp":None,"streak":0,
        "nfts":{},"auto_trading":{"enabled":False,"strategies":[],"budget":0,"stop_loss":0.1,"take_profit":0.2},
        "gambling": {"total_won":0,"total_lost":0, "games_played":0, "last_daily_spin":None,"vip_status":False,"highest_bet":0,"games_today":0,"last_game_date":None},
        "security": {"ip_hash":None,"suspicious_activity":0,"last_login":None,"failed_attempts":0},
        "analytics": {"total_earned":0,"total_spent":0,"best_investment":0,"worst_investment":0,"trading_history":[]},
        "gems":0,"achievements":{},"gem_history":[],"last_gem_claim":None,
        "premium_features": {"copy_trading": False, "advanced_analytics": False, "priority_support": False},
        "dividend_tracker":{}, "social": {"guild_contributions":0,"copy_trades":[],"social_trades":0}
    }
    if not data: data = base.copy()
    for k,v in base.items():
        if k not in data: data[k]=v
    ref.set(data)   # persist upgrades
    return data

def update_user_data(user_id,data): db.reference(f'users/{user_id}').set(data)
def load_data(): return db.reference('users').get() or {}
def save_data(x): db.reference('users').set(x)

# === 4. Bot Ready Event (on_ready) ===
@bot.event
async def on_ready():
    print("🚀 Enhanced GetAlife Bot initializing...")
    try:
        setup_stock_news_commands(bot)
        print("✅ Stock news loaded")
        setup_enhanced_games(bot, get_user_data, update_user_data, db.reference())
        print("✅ Enhanced games loaded")
        setup_premium_economy(bot, get_user_data, update_user_data, db.reference())
        print("✅ Premium economy loaded")
        setup_missing_commands(bot, get_user_data, update_user_data, db.reference())
        setup_additional_commands(bot, get_user_data, update_user_data, db.reference())
        setup_command_fixes(bot, get_user_data, update_user_data, db.reference())
        setup_leaderboard_achievement_fix(bot, get_user_data, update_user_data, db.reference())
        setup_command_aliases(bot)
        print("✅ All features and fixes loaded successfully!")
    except Exception as e:
        print(f"❌ Error during feature setup: {e}")
    asyncio.create_task(sync_and_start())

async def sync_and_start():
    try:
        print("Syncing slash commands...")
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash commands worldwide.")
    except Exception as e:
        print(f"❌ Error syncing slash commands: {e}")
    try:
        start_background_tasks()
        print("✅ All background tasks launched.")
    except Exception as e:
        print(f"❌ Error launching background tasks: {e}")
    print(f"🤖 Bot ready as {bot.user}! New features active.")

# === 5. Slash Command Setup ===
@bot.tree.command(name="stock_split", description="[Admin] Trigger a stock split")
@app_commands.describe(symbol="Stock symbol", ratio="Split ratio (e.g., 2 for 2:1 split)")
async def stock_split(interaction: discord.Interaction, symbol:str, ratio:float):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ Not authorized.",ephemeral=True); return
    if ratio<=1:
        await interaction.response.send_message("❌ Ratio must be >1",ephemeral=True); return
    try:
        symbol = symbol.upper(); n=0
        all_users = db.reference('users').get() or {}
        for user_id, d in all_users.items():
            stocks = d.get('stocks',{})
            if symbol in stocks:
                stocks[symbol]['shares'] *= ratio; n += 1; update_user_data(user_id,d)
        em = discord.Embed(title="📊 Stock Split Executed",description=f"{ratio}:1 split for {symbol}", color=discord.Color.green())
        em.add_field(name="Details", value=f"Symbol: {symbol}\nRatio: {ratio}:1\nUsers affected: {n}")
        await interaction.response.send_message(embed=em)
    except Exception:
        await interaction.response.send_message("❌ Error in stock split!",ephemeral=True)

@bot.tree.command(name="advisor", description="AI portfolio advisor")
async def advisor(interaction: discord.Interaction):
    await interaction.response.defer()
    try:
        d=get_user_data(interaction.user.id); stocks=d.get('stocks',{})
        if not stocks:
            await interaction.followup.send(embed=discord.Embed(title="Portfolio Advisor", description="No stocks yet! Start investing.",color=0xffa500)); return
        total_invested = sum(s.get('invested', 0) for s in stocks.values())
        portfolio_size = len(stocks)
        vals,current,advice = {},0,[]
        async with aiohttp.ClientSession() as s:
            for symbol, info in stocks.items():
                try:
                    url=f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
                    async with s.get(url) as r:
                        if r.status==200:
                            result = await r.json(); price=result.get('c')
                            if price: sh=info.get('shares',0);cv=sh*price;vals[symbol]={"current_value":cv,"invested":info.get('invested',0),"gain_loss":cv-info.get('invested',0)};current+=cv
                except: continue
        if portfolio_size < 5:
            advice.append("🎯 Diversify: Aim for 5-10 stocks.")
        if vals:
            maxpct = max((x['current_value'] for x in vals.values()),default=0)
            if current and maxpct/current*100>30:
                advice.append("⚠️ Concentration: >30% in one stock.")
        if current>0:
            gain = current-total_invested
            perf = (gain/total_invested)*100 if total_invested>0 else 0
            if perf>20:
                advice.append(f"🎉 Performance: Up {perf:.1f}%!")
            elif perf<-10:
                advice.append(f"📉 Down {perf:.1f}%. Reconsider risk.")
        if total_invested<1000:
            advice.append("💰 Boost your portfolio size as you grow.")
        em=discord.Embed(title="🤖 AI Portfolio Advisor",description="Personalized advice",color=0x3498db)
        em.add_field(name="Portfolio",value=f"Stocks: {portfolio_size}\nInvested: ${total_invested:,.2f}\nCur: ${current:,.2f}")
        if vals:
            best=max(vals.items(),key=lambda x:x[1]['gain_loss']);worst=min(vals.items(),key=lambda x:x[1]['gain_loss'])
            em.add_field(name="Performance",value=f"Best: {best[0]}({best[1]['gain_loss']:+.2f})\nWorst: {worst[0]}({worst[1]['gain_loss']:+.2f})",inline=True)
        em.add_field(name="Advice",value="\n".join(advice) if advice else "Well-balanced portfolio!",inline=False)
        em.set_footer(text="Automated advice only. Always do own research.")
        await interaction.followup.send(embed=em)
    except Exception:
        await interaction.followup.send("❌ Error generating advice!")

@bot.tree.command(name="guild_deposit", description="Contribute to the server's shared fund")
@app_commands.describe(amount="Amount to contribute")
async def guild_deposit(interaction: discord.Interaction, amount:float):
    try:
        if amount<=0: await interaction.response.send_message("❌ Amount must be positive!",ephemeral=True); return
        d = get_user_data(interaction.user.id)
        if d['wallet']<amount: await interaction.response.send_message(f"❌ Insufficient funds!",ephemeral=True); return
        d['wallet']-=amount; d['social']['guild_contributions']+=amount; update_user_data(interaction.user.id,d)
        gref=db.reference(f'guilds/{interaction.guild.id}');g=gref.get()or{'shared_fund':0,'contributors':{}}
        g['shared_fund']+=amount
        g['contributors'][str(interaction.user.id)]=g['contributors'].get(str(interaction.user.id),0)+amount
        gref.set(g)
        em=discord.Embed(title="🏛 Guild Contribution Successful",description=f"You contributed ${amount:,.2f}!",color=discord.Color.green())
        em.add_field(name='Guild Fund',value=f"${g['shared_fund']:,.2f}")
        em.add_field(name='Your Total',value=f"${d['social']['guild_contributions']:,.2f}")
        await interaction.response.send_message(embed=em)
    except Exception: await interaction.response.send_message("❌ Error processing!",ephemeral=True)

@bot.tree.command(name="copy_trade", description="Copy another user's trades")
@app_commands.describe(user="User to copy")
async def copy_trade(interaction: discord.Interaction, user:discord.User):
    try:
        if user.id==interaction.user.id or user.bot:
            await interaction.response.send_message("❌ Invalid target",ephemeral=True);return
        d=get_user_data(interaction.user.id); t=get_user_data(user.id)
        if not t.get('stocks'): await interaction.response.send_message("❌ No investments to copy!",ephemeral=True);return
        if str(user.id) in d['social'].setdefault('copy_trades',[]):
            await interaction.response.send_message("❌ Already copying!",ephemeral=True);return
        d['social']['copy_trades'].append(str(user.id));update_user_data(interaction.user.id,d)
        em=discord.Embed(title="🤝 Copy Trading Activated",description=f"Copying {user.display_name}")
        em.add_field(name='Their Portfolio',value=f"Stocks: {len(t['stocks'])}\nInvested: ${sum(s.get('invested',0) for s in t['stocks'].values()):,.2f}")
        em.add_field(name='How it works',value="You may copy their trade decisions within 5 minutes of notification.")
        await interaction.response.send_message(embed=em)
    except Exception: await interaction.response.send_message("❌ Error setting up copy trading!",ephemeral=True)

@bot.tree.command(name="open_box", description="Open a lootbox!")
@app_commands.describe(box_type="bronze/silver/gold")
async def open_box(interaction: discord.Interaction, box_type:str):
    try:
        box_type=box_type.lower()
        box_data={'bronze':{'cost':500,'nft_chance':0.3 ,'gem_min':5 ,'gem_max':15 ,'coin_min':200 ,'coin_max':800},'silver':{'cost':2000,'nft_chance':0.5,'gem_min':15,'gem_max':35,'coin_min':800,'coin_max':2500},'gold':{'cost':5000,'nft_chance':0.8 ,'gem_min':35 ,'gem_max':75 ,'coin_min':2000,'coin_max':8000}}
        if box_type not in box_data:
            await interaction.response.send_message("❌ Must be bronze/silver/gold.",ephemeral=True); return
        d = get_user_data(interaction.user.id);
        if d['wallet']<box_data[box_type]['cost']:
            await interaction.response.send_message(f"❌ Need ${box_data[box_type]['cost']:,} for that box!",ephemeral=True); return
        d['wallet'] -= box_data[box_type]['cost']
        gems=random.randint(box_data[box_type]['gem_min'],box_data[box_type]['gem_max'])
        coins=random.randint(box_data[box_type]['coin_min'],box_data[box_type]['coin_max'])
        d['gems']+=gems; d['wallet']+=coins
        rewards=[f"💎 {gems} gems",f"💰 ${coins:,}"]
        # NFT random chance
        if random.random()<box_data[box_type]['nft_chance']:
            try:
                from features.enhanced_games import generate_nft
                nft=await generate_nft()
                d['nfts'][nft['id']]=nft
                rewards.append(f"🖼️ {nft['rarity']} NFT: {nft['name']}")
            except:
                bg=random.randint(20,50);d['gems']+=bg;rewards.append(f"💎 Bonus {bg} gems")
        update_user_data(interaction.user.id,d)
        emoj={'bronze':'🟤','silver':'⚪','gold':'🟡'}
        em=discord.Embed(title=f"📦 {emoj[box_type]} {box_type.title()} Box Opened!",description="Here's your loot:",color=discord.Color.gold() if box_type=='gold' else discord.Color.light_grey() if box_type=='silver' else discord.Color.orange())
        em.add_field(name='Rewards',value="\n".join(rewards))
        em.add_field(name="New Balance",value=f"Wallet: ${d['wallet']:,}\nGems: {d['gems']:,}")
        await interaction.response.send_message(embed=em)
    except Exception:
        await interaction.response.send_message("❌ Error opening box!",ephemeral=True)

# === 6. Background Tasks (Every 24h) ===
@tasks.loop(hours=24)
async def process_dividends():
    try:
        all_users = db.reference('users').get() or {}
        dividend_stocks={'AAPL':0.0025,'MSFT':0.002,'JNJ':0.003,'KO':0.0035,'PG':0.003}
        for uid,ud in all_users.items():
            stocks=ud.get('stocks',{})
            divt=ud.get('dividend_tracker',{})
            for symbol,info in stocks.items():
                if symbol in dividend_stocks:
                    sh=info.get('shares',0)
                    lastdiv=divt.get(symbol,{}).get('last_dividend')
                    if not lastdiv:
                        divt.setdefault(symbol,{})['last_dividend']=datetime_to_iso(get_utc_now());continue
                    last= parse_datetime_safe(lastdiv)
                    now= get_utc_now()
                    if last and calculate_time_difference(last,now).days>=7:
                        amt=sh*dividend_stocks[symbol]*100
                        ud['wallet']+=amt
                        divt[symbol]['last_dividend']=datetime_to_iso(now)
                        divt[symbol]['total_received']=divt[symbol].get('total_received',0)+amt
                        ud['dividend_tracker']=divt
                        update_user_data(uid,ud)
    except Exception as e: print(f"Error in dividends: {e}")

@tasks.loop(hours=24)
async def reset_daily_counters():
    try:
        all_users=db.reference('users').get() or {}; today=get_utc_now().date().isoformat()
        for user_id, user_data in all_users.items():
            g=user_data.get('gambling',{})
            if g.get('last_game_date')!=today:
                g['games_today']=0;g['last_game_date']=today;user_data['gambling']=g;update_user_data(user_id,user_data)
    except Exception as e: print(f"Error in reset_daily_counters: {e}")

# === 7. Command Aliases ===
def setup_command_aliases(bot):
    try:
        async def bal_cb(interaction):
            c=bot.tree.get_command("balance"); await c.callback(interaction) if c else await interaction.response.send_message("Cmd not found",ephemeral=True)
        async def port_cb(interaction):
            c=bot.tree.get_command("portfolio"); await c.callback(interaction) if c else await interaction.response.send_message("Cmd not found",ephemeral=True)
        async def lb_cb(interaction):
            c=bot.tree.get_command("leaderboard_fixed"); await c.callback(interaction) if c else await interaction.response.send_message("Cmd not found",ephemeral=True)
        async def ach_cb(interaction):
            c=bot.tree.get_command("achievements_fixed"); await c.callback(interaction) if c else await interaction.response.send_message("Cmd not found",ephemeral=True)
        bot.tree.add_command(app_commands.Command(name="bal",description="Alias for balance",callback=bal_cb))
        bot.tree.add_command(app_commands.Command(name="port",description="Alias for portfolio",callback=port_cb))
        bot.tree.add_command(app_commands.Command(name="lb",description="Alias for leaderboard_fixed",callback=lb_cb))
        bot.tree.add_command(app_commands.Command(name="ach",description="Alias for achievements_fixed",callback=ach_cb))
        print("✅ Aliases registered.")
    except Exception as e: print(f"❌ Alias error: {e}")

# === 8. Classic Commands ===
@bot.command(aliases=['sal'])
async def salary(ctx):
    user_id=ctx.author.id;d=get_user_data(user_id);now=get_utc_now()
    global premium_features
    if d['last_salary_time']:
        last=parse_datetime_safe(d['last_salary_time'])
        if last:
            delta=calculate_time_difference(last,now)
            if delta<timedelta(hours=12):
                rem=timedelta(hours=12)-delta;await ctx.send(f"Salary claimed. Try again in {rem}");return
            d['streak']=d['streak']+1 if delta<=timedelta(hours=24) else 1
        else: d['streak']=1
    else: d['streak']=1
    base=1000;bonus=d['streak']*50;total=base+bonus;d['wallet']+=total;d['last_salary_time']=datetime_to_iso(now)
    # Achievements
    try:
        if 'premium_features' in globals() and premium_features is not None and hasattr(premium_features,'check_achievements'):
            newly=premium_features['check_achievements'](user_id)
            if newly:
                txt=", ".join([premium_features['achievement_system'].achievements[a]['name'] for a in newly])
                await ctx.send(f"🎉 Achievement unlocked: {txt}!")
    except: pass
    update_user_data(user_id,d)
    await ctx.send(f"You received ${total} (${base}+${bonus} streak bonus). Streak: {d['streak']}.")

# === 9. Background Task Orchestration ===
def start_background_tasks():
    try:
        if not apply_fd_interest.is_running(): apply_fd_interest.start()
        if not process_dividends.is_running(): process_dividends.start()
        if not reset_daily_counters.is_running(): reset_daily_counters.start()
        print("✅ Background tasks started.")
    except Exception as e: print(f"❌ Could not start backgrounds: {e}")

@tasks.loop(hours=24)
async def apply_fd_interest():
    try:
        all_users=load_data(); now=get_utc_now()
        for uid,ud in all_users.items():
            if ud['bank']>0:
                t=ud.get('bank_interest_timestamp');
                last=parse_datetime_safe(t) if t else None
                days=calculate_time_difference(last,now).days if last else 1
                if days>0:
                    ud['bank']*=(1.01)**days; ud['bank_interest_timestamp']=datetime_to_iso(now)
        save_data(all_users)
    except Exception as e: print(f"FD Interest err: {e}")

# === 10. Final Launch ===
if __name__=="__main__":
    print("🚀 Launching Enhanced GetAlife Bot...")
    print("📁 Make sure 'features/' and .env keys exist!")
    bot.run(DISCORD_BOT_TOKEN)
