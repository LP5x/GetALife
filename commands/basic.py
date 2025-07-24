"""
Basic commands module for GetAlife Bot
Contains help, balance, salary, version, and leaderboard commands
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta, timezone
import asyncio

# Import required functions and classes from main bot
from utils.database import get_db_manager

# Initialize database manager
db_manager = get_db_manager()

# Compatibility wrapper functions for existing code
def get_user_data(user_id):
    """Compatibility wrapper for get_user_data"""
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(db_manager.get_user_data(user_id))
    except RuntimeError:
        return asyncio.run(db_manager.get_user_data(user_id))

def update_user_data(user_id, user_data):
    """Compatibility wrapper for update_user_data"""
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(db_manager.update_user_data(user_id, user_data))
    except RuntimeError:
        return asyncio.run(db_manager.update_user_data(user_id, user_data))

# Constants from main bot
BOT_VERSION = "3.1"
BOT_OWNER = "LP5x"
BOT_LEAD_DEVELOPER = "Itz-Affan"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

# Help Command Pagination View
class HelpView(ui.View):
    def __init__(self, user_id, is_admin=False):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.is_admin = is_admin
        self.current_page = 0
        # Calculate max pages dynamically based on actual embeds
        self.all_embeds = self.get_all_embeds()
        self.max_pages = len(self.all_embeds)
    
    def get_all_embeds(self):
        """Get all embeds to determine total pages dynamically"""
        # Create the actual embeds list to count real pages
        embeds = [
            # Page 0: Basic Commands
            "basic",
            # Page 1: Banking Commands  
            "banking",
            # Page 2: Stock Trading & Automation
            "trading", 
            # Page 3: NFTs & Marketplace
            "nfts",
            # Page 4: Casino & Gambling
            "casino",
            # Page 5: Social & Advanced Features
            "social",
            # Page 6: Career System Help
            "careers",
            # Page 7: Clan System Help
            "clans",
            # Page 8: Quick Command Reference
            "reference"
        ]
        
        # Add admin page if user is admin
        if self.is_admin:
            embeds.append("admin")  # This becomes the last page
        
        return list(range(len(embeds)))
    
    def update_button_states(self):
        """Update button enabled/disabled states based on current page"""
        # Find the buttons in the view
        for item in self.children:
            if hasattr(item, 'emoji'):
                if item.emoji == '⬅️':  # Previous button
                    item.disabled = (self.current_page <= 0)
                elif item.emoji == '➡️':  # Next button
                    item.disabled = (self.current_page >= self.max_pages - 1)
    
    def get_embed(self, page: int):
        embeds = [
            # Page 0: Basic Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Basic Commands",
                description=f"Essential commands to get started with the elite financial bot\n\n**Version:** {BOT_VERSION}\n**Owner:** {BOT_OWNER}\n**Lead Developer:** {BOT_LEAD_DEVELOPER}",
                color=discord.Color.blue()
            ).add_field(
                name="💵 Core Commands",
                value=(
                    "`!salary` / `!sal` - Claim your salary (12h cooldown, streak bonus)\n"
                    "`!balance` / `!bal` - Show your elite financial dashboard\n"
                    "`!analytics` / `!stats` / `!performance` - Advanced performance analytics\n"
                    "`!help` - Show this comprehensive help menu\n"
                    "`!version` / `!v` / `!info` - Show bot version and developer info\n"
                    "`!leaderboard` / `!ldb` - Global net worth rankings\n"
                    "`!serverleaderboard` / `!sldb` - Server-specific rankings"
                ),
                inline=False
            ).add_field(
                name="🏆 User Tiers",
                value=(
                    "🌱 **Aspiring Entrepreneur** - $0+\n"
                    "🥉 **Bronze Saver** - $10K+\n"
                    "🥈 **Silver Trader** - $50K+\n"
                    "🥇 **Gold Investor** - $100K+\n"
                    "🏆 **Platinum Mogul** - $500K+\n"
                    "💎 **Diamond Elite** - $1M+"
                ),
                inline=False
            ),
            
            # Page 1: Banking Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Banking & Investments",
                description="Manage your money with advanced banking and investment features",
                color=discord.Color.green()
            ).add_field(
                name="🏦 Banking Commands",
                value=(
                    "`!deposit_bank` / `!dbk <amount>` - Deposit money to bank\n"
                    "`!withdraw_bank` / `!wbk <amount>` - Withdraw money from bank\n"
                    "`!analytics` / `!stats` / `!performance` - View performance analytics\n"
                    "💡 Use k/m/b/t suffixes: `!dbk 5k` = $5,000"
                ),
                inline=False
            ).add_field(
                name="📈 Fixed Deposit Commands",
                value=(
                    "`!deposit_fd` / `!dfd <amount> [duration]` - Create FD (7-365 days)\n"
                    "`!withdraw_fd` / `!wfd [fd_number]` - Withdraw specific FD\n"
                    "`!fd_status` / `!fds` - Check detailed FD status\n"
                    "💡 Interactive buttons for easy FD management"
                ),
                inline=False
            ).add_field(
                name="📊 Interest Rates & Returns",
                value=(
                    "• **< 30 days:** 5% per day (FD)\n"
                    "• **30-59 days:** 7% per day (FD)\n"
                    "• **60+ days:** 10% per day (FD)\n"
                    "• **Bank:** 1% per day\n"
                    "• **Stocks:** Real market performance"
                ),
                inline=False
            ),
            
            # Page 2: Stock Trading & Automation
            discord.Embed(
                title="💰 GetAlife Bot Help - Stock Trading & Automation",
                description="Real-time stock trading with AI-powered automation",
                color=discord.Color.gold()
            ).add_field(
                name="📊 Manual Trading Commands",
                value=(
                    "`!stock <symbol>` - Get current stock price\n"
                    "`!invest` / `!inv <symbol> <amount>` - Invest in stocks\n"
                    "`!sell <symbol> <shares/$amount/all>` - Enhanced selling (shares, $amount, or all)\n"
                    "`!portfolio` / `!pf` - View detailed portfolio (zero stocks auto-removed)\n"
                    "`!sales_history` / `!sold` / `!sales` - View complete stock sales history\n"
                    "`!track_stock <symbol>` - Track stock in channel"
                ),
                inline=False
            ).add_field(
                name="🤖 Automated Trading",
                value=(
                    "`!auto_trading` / `!autotrade` - Access automation system\n"
                    "`!add_strategy` / `!addstrat <symbol> <budget> <type>` - Add AI strategy\n"
                    "`!toggle_trading` / `!toggletrade` - Enable/disable automation\n"
                    "`!set_risk` / `!setrisk <stop%> <profit%>` - Configure risk\n"
                    "**Types:** momentum, mean_reversion, breakout"
                ),
                inline=False
            ).add_field(
                name="📈 Advanced Trading Features",
                value=(
                    "**Tech Stocks:** AAPL, GOOGL, MSFT, TSLA, NVDA\n"
                    "**Finance:** JPM, BAC, WFC, GS\n"
                    "• Real-time market data & AI-powered strategies\n"
                    "• Advanced technical indicators (RSI, MACD, Bollinger)\n"
                    "• Dynamic risk management & position sizing"
                ),
                inline=False
            ),
            
            # Additional pages would continue here...
            # For now, adding placeholder pages
            discord.Embed(title="NFTs & Marketplace", description="NFT commands coming soon...", color=discord.Color.purple()),
            discord.Embed(title="Casino & Gambling", description="Casino commands coming soon...", color=discord.Color.red()),
            discord.Embed(title="Social & Advanced Features", description="Social commands coming soon...", color=discord.Color.orange()),
            discord.Embed(title="Career System Help", description="Career commands coming soon...", color=discord.Color.teal()),
            discord.Embed(title="Clan System Help", description="Clan commands coming soon...", color=discord.Color.dark_blue()),
            discord.Embed(title="Quick Command Reference", description="Quick reference coming soon...", color=discord.Color.light_grey()),
        ]
        
        # Add admin page if user is admin
        if self.is_admin:
            embeds.append(
                discord.Embed(
                    title="🔧 Admin Commands",
                    description="Administrative commands for bot management",
                    color=discord.Color.dark_red()
                ).add_field(
                    name="💰 Money Management",
                    value=(
                        "`!give_money <user> <amount>` - Give money to user\n"
                        "`!give_stock <user> <symbol> <amount>` - Give stock to user\n"
                        "`/give_money` - Slash version of give money\n"
                        "`/give_stock` - Slash version of give stock"
                    ),
                    inline=False
                )
            )
        
        if page < len(embeds):
            embed = embeds[page]
            embed.set_footer(text=f"Page {page + 1}/{self.max_pages} • Use buttons to navigate")
            return embed
        else:
            return embeds[0]  # Fallback to first page
    
    @ui.button(emoji='⬅️', style=discord.ButtonStyle.primary)
    async def previous_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This help menu is not for you!", ephemeral=True)
            return
        
        if self.current_page > 0:
            self.current_page -= 1
            self.update_button_states()
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(emoji='➡️', style=discord.ButtonStyle.primary)
    async def next_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This help menu is not for you!", ephemeral=True)
            return
        
        if self.current_page < self.max_pages - 1:
            self.current_page += 1
            self.update_button_states()
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(emoji='🏠', style=discord.ButtonStyle.secondary)
    async def home_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This help menu is not for you!", ephemeral=True)
            return
        
        self.current_page = 0
        self.update_button_states()
        embed = self.get_embed(self.current_page)
        await interaction.response.edit_message(embed=embed, view=self)

# Balance View and Modals (simplified versions)
class BalanceView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh Balance', style=discord.ButtonStyle.gray, emoji='♻️')
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        # Refresh the balance embed
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

def create_balance_embed_and_view(user_id):
    """Create balance embed and view for a user"""
    data = get_user_data(user_id)
    
    # Calculate totals
    wallet = data.get('wallet', 0)
    bank = data.get('bank', 0)
    fd_value = sum(fd.get("amount", 0) for fd in data.get("fds", []) if not fd.get("isWithdrawn", False))
    stock_value = sum(stock.get("invested", 0) for stock in data.get("stocks", {}).values())
    net_worth = wallet + bank + fd_value + stock_value
    
    # Create embed
    embed = discord.Embed(
        title="💰 Your Financial Dashboard",
        description=f"Complete overview of your financial empire",
        color=discord.Color.gold()
    )
    
    embed.add_field(
        name="💵 Wallet",
        value=f"${wallet:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="🏦 Bank",
        value=f"${bank:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="📈 Fixed Deposits",
        value=f"${fd_value:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="📊 Stock Portfolio",
        value=f"${stock_value:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="💎 Net Worth",
        value=f"${net_worth:,.2f}",
        inline=True
    )
    
    embed.add_field(
        name="🔥 Salary Streak",
        value=f"{data.get('streak', 0)} days",
        inline=True
    )
    
    embed.set_footer(text="Use buttons below for quick actions")
    embed.timestamp = datetime.now(timezone.utc)
    
    # Create view with buttons
    view = BalanceView(user_id)
    
    return embed, view

def setup_basic_commands(bot):
    """Setup function to register all basic commands"""
    
    @bot.command(name="help")
    async def help_command(ctx):
        """Display interactive help menu with pagination."""
        is_admin = str(ctx.author.id) in ADMIN_IDS
        view = HelpView(ctx.author.id, is_admin)
        embed = view.get_embed(0)
        await ctx.send(embed=embed, view=view)

    @bot.command(name="version", aliases=["v", "info"])
    async def version_command(ctx):
        """Display bot version and developer information."""
        embed = discord.Embed(
            title="🤖 GetAlife Bot Information",
            description="Discord Financial Empire Bot",
            color=discord.Color.blue()
        )
        embed.add_field(name="Version", value=BOT_VERSION, inline=True)
        embed.add_field(name="Owner", value=BOT_OWNER, inline=True)
        embed.add_field(name="Lead Developer", value=BOT_LEAD_DEVELOPER, inline=True)
        embed.add_field(name="Language", value="Python 3.11+", inline=True)
        embed.add_field(name="Framework", value="Discord.py", inline=True)
        embed.add_field(name="Database", value="Firebase", inline=True)
        embed.add_field(name="Features", value="Stock Trading, NFTs, Clans, Casino", inline=False)
        embed.set_footer(text="Use !help for commands")
        embed.timestamp = datetime.now(timezone.utc)
        await ctx.send(embed=embed)

    @bot.tree.command(name="version", description="Show bot version and developer information")
    async def version_slash(interaction: discord.Interaction):
        """Display bot version and developer information."""
        embed = discord.Embed(
            title="🤖 GetAlife Bot Information",
            description="Discord Financial Empire Bot",
            color=discord.Color.blue()
        )
        embed.add_field(name="Version", value=BOT_VERSION, inline=True)
        embed.add_field(name="Owner", value=BOT_OWNER, inline=True)
        embed.add_field(name="Lead Developer", value=BOT_LEAD_DEVELOPER, inline=True)
        embed.add_field(name="Language", value="Python 3.11+", inline=True)
        embed.add_field(name="Framework", value="Discord.py", inline=True)
        embed.add_field(name="Database", value="Firebase", inline=True)
        embed.add_field(name="Features", value="Stock Trading, NFTs, Clans, Casino", inline=False)
        embed.set_footer(text="Use /help for commands")
        embed.timestamp = datetime.now(timezone.utc)
        await interaction.response.send_message(embed=embed)

    @bot.command(aliases=['bal'])
    async def balance(ctx):
        """Show user's financial dashboard"""
        embed, view = create_balance_embed_and_view(ctx.author.id)
        if view:
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send(embed=embed)

    @bot.tree.command(name="balance", description="Show your wallet, bank, FD, and stocks balance")
    async def balance_slash(interaction: discord.Interaction):
        """Show user's financial dashboard"""
        try:
            embed, view = create_balance_embed_and_view(interaction.user.id)
            if view:
                await interaction.response.send_message(embed=embed, view=view)
            else:
                await interaction.response.send_message(embed=embed)
        except Exception as e:
            await interaction.response.send_message(f"❌ Error loading balance: {str(e)}", ephemeral=True)

    @bot.command(aliases=['sal'])
    async def salary(ctx):
        """Claim your salary with streak bonus"""
        user_id = ctx.author.id
        data = get_user_data(user_id)
        now = datetime.now(timezone.utc)

        if data['last_salary_time']:
            try:
                last_time = datetime.fromisoformat(data['last_salary_time'])
                # Ensure both datetimes are timezone-naive
                if last_time.tzinfo is not None:
                    last_time = last_time.astimezone(timezone.utc).replace(tzinfo=None)
                if now - last_time < timedelta(hours=12):
                    remaining = timedelta(hours=12) - (now - last_time)
                    await ctx.send(f"You already claimed your salary. Try again in {remaining}.")
                    return
                if now - last_time <= timedelta(hours=24):
                    data['streak'] += 1
                else:
                    data['streak'] = 0  # Reset to 0 (broken streak)
            except (ValueError, TypeError):
                # If parsing fails, reset streak
                data['streak'] = 0
        else:
            data['streak'] = 0  # First time claiming starts at 0

        base_salary = 1000
        bonus = data['streak'] * 50
        total = base_salary + bonus
        data['wallet'] += total
        data['last_salary_time'] = now.isoformat()
        update_user_data(user_id, data)
        await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")

    @bot.tree.command(name="salary", description="Claim your salary (12h cooldown, streak bonus)")
    async def salary_slash(interaction: discord.Interaction):
        """Claim your salary with streak bonus"""
        try:
            user_id = interaction.user.id
            data = get_user_data(user_id)
            now = datetime.now(timezone.utc)

            if data['last_salary_time']:
                try:
                    last_time = datetime.fromisoformat(data['last_salary_time'])
                    # Ensure both datetimes are timezone-naive
                    if last_time.tzinfo is not None:
                        last_time = last_time.astimezone(timezone.utc).replace(tzinfo=None)
                    if now - last_time < timedelta(hours=12):
                        remaining = timedelta(hours=12) - (now - last_time)
                        await interaction.response.send_message(f"You already claimed your salary. Try again in {remaining}.", ephemeral=True)
                        return
                    if now - last_time <= timedelta(hours=24):
                        data['streak'] += 1
                    else:
                        data['streak'] = 0  # Reset to 0 (broken streak)
                except (ValueError, TypeError):
                    # If parsing fails, reset streak
                    data['streak'] = 0
            else:
                data['streak'] = 0  # First time claiming starts at 0

            base_salary = 1000
            bonus = data['streak'] * 50
            total = base_salary + bonus
            data['wallet'] += total
            data['last_salary_time'] = now.isoformat()
            update_user_data(user_id, data)
            await interaction.response.send_message(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")
        except Exception as e:
            await interaction.response.send_message(f"❌ Error claiming salary: {str(e)}", ephemeral=True)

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
            await send_global_leaderboard(interaction=interaction, show_buttons=True, bot_instance=bot)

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
                await send_global_leaderboard(interaction=interaction, show_buttons=True, bot_instance=bot)
            else:
                await send_server_filtered_leaderboard(
                    guild=interaction.guild,
                    send=interaction.followup.send,
                    show_buttons=True
                )

    async def send_global_leaderboard(ctx=None, interaction=None, show_buttons=False, bot_instance=None):
        """
        Show the global leaderboard of top users by net worth.
        Can be called from both classic commands (ctx) and slash commands (interaction).
        """
        data = await db_manager.get_all_users()
        rankings = []

        for user_id, user_data in data.items():
            try:
                user_id_int = int(user_id)

                if ctx:
                    user = ctx.guild.get_member(user_id_int) or await bot_instance.fetch_user(user_id_int)
                else:
                    user = interaction.guild.get_member(user_id_int) or await bot_instance.fetch_user(user_id_int)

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
        embed.timestamp = datetime.now(timezone.utc)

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

    async def send_server_filtered_leaderboard(guild, send, show_buttons=False):
        """
        Displays a per-server leaderboard by checking only the users who are in the current server,
        using the global 'users' Firebase structure.
        """
        data = await db_manager.get_all_users()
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
        embed.timestamp = datetime.now(timezone.utc)

        view = LeaderboardView(is_global=False, guild=guild) if show_buttons else None
        
        if view:
            await send(embed=embed, view=view)
        else:
            await send(embed=embed)

    @bot.command(name="leaderboard", aliases=["ldb"])
    async def leaderboard(ctx):
        """Classic prefix version of the global leaderboard"""
        await send_global_leaderboard(ctx=ctx, show_buttons=True, bot_instance=bot)
        
    @bot.tree.command(name="leaderboard", description="Show the global net worth leaderboard.")
    async def leaderboard_slash(interaction: discord.Interaction):
        """Slash command version of the global leaderboard"""
        await interaction.response.defer()
        await send_global_leaderboard(interaction=interaction, show_buttons=True, bot_instance=bot)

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

    print("✅ Basic commands module loaded successfully")