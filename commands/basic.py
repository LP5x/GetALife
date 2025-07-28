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
async def get_user_data(user_id):
    """Async wrapper for get_user_data"""
    return await db_manager.get_user_data(user_id)

async def update_user_data(user_id, user_data):
    """Async wrapper for update_user_data"""
    return await db_manager.update_user_data(user_id, user_data)

# Constants from main bot
BOT_VERSION = "4.2"
BOT_OWNER = "LP5x"
BOT_LEAD_DEVELOPER = "Itz-Affan"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

# Enhanced Help Command Pagination View with Dynamic Command Discovery
class HelpView(ui.View):
    def __init__(self, user_id, is_admin=False, bot=None):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.is_admin = is_admin
        self.bot = bot
        self.current_page = 0
        # Calculate max pages dynamically based on actual available commands
        self.categories = self.get_available_categories()
        self.max_pages = len(self.categories)
    
    def get_available_categories(self):
        """Get all available command categories based on loaded bot modules"""
        # Base categories always available
        base_categories = [
            {
                'name': 'basic',
                'title': '💰 Basic Commands',
                'description': 'Essential commands to get started with the financial bot',
                'color': 0x0099ff,  # Blue
                'always_available': True
            },
            {
                'name': 'banking',
                'title': '🏦 Banking & Investments',
                'description': 'Manage your money with banking and investment features',
                'color': 0x00ff00,  # Green
                'always_available': True
            },
            {
                'name': 'casino',
                'title': '🎰 Casino & Gambling',
                'description': 'Test your luck with various casino games',
                'color': 0xff0000,  # Red
                'always_available': True
            },
            {
                'name': 'trading',
                'title': '📊 Stock Trading & Automation',
                'description': 'Real-time stock trading with AI-powered automation',
                'color': 0xffd700,  # Gold
                'always_available': True
            }
        ]
        
        # Feature-dependent categories (check if modules are loaded)
        feature_categories = [
            {
                'name': 'nfts',
                'title': '🖼️ NFTs & Marketplace',
                'description': 'Trade, collect, and manage digital assets',
                'color': 0x800080,  # Purple
                'module_check': 'features.nft_system'
            },
            {
                'name': 'clans',
                'title': '🏰 Clan System',
                'description': 'Team up with others for exclusive benefits',
                'color': 0x000080,  # Dark Blue
                'module_check': 'features.clan_integration'
            },
            {
                'name': 'premium',
                'title': '💎 Premium Economy',
                'description': 'Gems, achievements, and premium features',
                'color': 0xff6600,  # Orange
                'module_check': 'features.premium_economy'
            },
            {
                'name': 'advanced',
                'title': '🚀 Advanced Features',
                'description': 'Enhanced games, news, and community features',
                'color': 0x00ffff,  # Cyan
                'module_check': 'features.enhanced_games'
            }
        ]
        
        # Add quick reference category (always last before admin)
        quick_ref_category = {
            'name': 'reference',
            'title': '📋 Quick Reference',
            'description': 'Compact overview of all available commands',
            'color': 0x808080,  # Gray
            'always_available': True
        }
        
        # Build final categories list
        categories = base_categories.copy()
        
        # Check if feature modules are loaded
        if self.bot and hasattr(self.bot, 'loaded_modules'):
            loaded_modules = self.bot.loaded_modules
            for cat in feature_categories:
                # Check if any related module is loaded
                module_loaded = any(cat['module_check'] in module for module in loaded_modules)
                if module_loaded:
                    categories.append(cat)
        
        # Add quick reference category
        categories.append(quick_ref_category)
        
        # Add admin category if user is admin
        if self.is_admin:
            categories.append({
                'name': 'admin',
                'title': '🔧 Admin Commands',
                'description': 'Administrative commands for bot management',
                'color': 0x8b0000,  # Dark Red
                'always_available': False
            })
        
        return categories
    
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
        """Generate embed for the specified page based on available categories"""
        if page >= len(self.categories):
            page = 0
        
        category = self.categories[page]
        
        # Create embed with category-specific styling
        embed = discord.Embed(
            title=f"{category['title']}",
            description=category['description'],
            color=category['color']
        )
        
        # Add content based on category type
        if category['name'] == 'basic':
            self._add_basic_commands(embed)
        elif category['name'] == 'banking':
            self._add_banking_commands(embed)
        elif category['name'] == 'casino':
            self._add_casino_commands(embed)
        elif category['name'] == 'trading':
            self._add_trading_commands(embed)
        elif category['name'] == 'nfts':
            self._add_nft_commands(embed)
        elif category['name'] == 'clans':
            self._add_clan_commands(embed)
        elif category['name'] == 'premium':
            self._add_premium_commands(embed)
        elif category['name'] == 'advanced':
            self._add_advanced_commands(embed)
        elif category['name'] == 'reference':
            self._add_quick_reference(embed)
        elif category['name'] == 'admin':
            self._add_admin_commands(embed)
        
        # Add footer with navigation info
        embed.set_footer(text=f"Page {page + 1}/{self.max_pages} • Use buttons to navigate • Total commands: {self._count_total_commands()}")
        embed.timestamp = datetime.now(timezone.utc)
        
        return embed
    
    def _add_basic_commands(self, embed):
        """Add basic commands to embed"""
        embed.add_field(
            name="💵 Core Commands",
            value=(
                "`!salary` / `/salary` - Claim daily salary (12h cooldown, streak bonus)\n"
                "`!balance` / `/balance` - View your complete financial dashboard\n"
                "`!analytics` / `/analytics` - Advanced performance analytics\n"
                "`!help` - Show this comprehensive help menu\n"
                "`!version` / `/version` - Bot version and developer info\n"
                "`!leaderboard` / `/leaderboard` - Global net worth rankings\n"
                "`!serverleaderboard` / `/serverleaderboard` - Server rankings"
            ),
            inline=False
        )
        
        embed.add_field(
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
        )
        
        embed.add_field(
            name="ℹ️ Bot Information",
            value=f"**Version:** {BOT_VERSION}\n**Owner:** {BOT_OWNER}\n**Lead Developer:** {BOT_LEAD_DEVELOPER}",
            inline=True
        )
    
    def _add_banking_commands(self, embed):
        """Add banking commands to embed"""
        embed.add_field(
            name="🏦 Basic Banking",
            value=(
                "`!deposit_bank` / `!dbk <amount>` - Deposit to bank (1% daily interest)\n"
                "`!withdraw_bank` / `!wbk <amount>` - Withdraw from bank\n"
                "💡 Supports k/m/b/t suffixes: `!dbk 5k` = $5,000"
            ),
            inline=False
        )
        
        embed.add_field(
            name="📈 Fixed Deposits (High Yield)",
            value=(
                "`!deposit_fd` / `!dfd <amount> [days]` - Create FD (1-365 days)\n"
                "`!withdraw_fd` / `!wfd [number]` - Withdraw specific FD\n"
                "`!fd_status` / `!fds` - Check all FD statuses\n"
                "💡 Interactive buttons for easy management"
            ),
            inline=False
        )
        
        embed.add_field(
            name="📊 Interest Rates & Analytics",
            value=(
                "**FD Rates:** 5% (<30d), 7% (30-59d), 10% (60d+) per day\n"
                "**Bank Rate:** 1% per day\n"
                "`!analytics` - Detailed performance metrics"
            ),
            inline=False
        )
    
    def _add_casino_commands(self, embed):
        """Add casino commands to embed"""
        embed.add_field(
            name="🎲 Casino Games",
            value=(
                "`!casino` - Access gaming lobby with statistics\n"
                "`!slots <bet>` - Slot machine (min $10, up to 100x multiplier)\n"
                "`!dice <bet> <high/low>` - Dice prediction (min $5, 2x payout)\n"
                "`!roulette <bet> <type>` - Classic roulette (red/black/odd/even/numbers)\n"
                "`!rps <bet> <choice>` - Rock Paper Scissors (2x win payout)"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎯 Game Details",
            value=(
                "**Slots:** 💎=100x, 7️⃣=50x, 🔔=20x, others=10x (3 match)\n"
                "**Dice:** High (7+) or Low (6-), 2x payout\n"
                "**Roulette:** Numbers=36x, colors/parity=2x\n"
                "**Statistics:** `!gambling_stats` - View your P&L"
            ),
            inline=False
        )
    
    def _add_trading_commands(self, embed):
        """Add trading commands to embed"""
        embed.add_field(
            name="📊 Manual Trading",
            value=(
                "`!stock <symbol>` - Get real-time stock price\n"
                "`!invest` / `!inv <symbol> <amount>` - Buy stocks\n"
                "`!sell <symbol> <shares/$amount/all>` - Sell stocks (flexible)\n"
                "`!portfolio` / `!pf` - View detailed portfolio\n"
                "`!sales_history` / `!sold` - Complete trading history"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🤖 AI-Powered Automation",
            value=(
                "`!auto_trading` / `!autotrade` - Access automation dashboard\n"
                "`!add_strategy <symbol> <budget> <type>` - Add AI strategy\n"
                "`!toggle_trading` - Enable/disable automation\n"
                "`!set_risk <stop%> <profit%>` - Configure risk management\n"
                "**Strategy Types:** momentum, mean_reversion, breakout"
            ),
            inline=False
        )
        
        embed.add_field(
            name="📈 Popular Stocks & Features",
            value=(
                "**Tech:** AAPL, GOOGL, MSFT, TSLA, NVDA, META\n"
                "**Finance:** JPM, BAC, WFC, GS, BRK.A\n"
                "• Real-time market data & technical indicators\n"
                "• Advanced risk management & position sizing"
            ),
            inline=False
        )
    
    def _add_nft_commands(self, embed):
        """Add NFT commands to embed"""
        embed.add_field(
            name="🎨 NFT Management",
            value=(
                "`!mint_nft` / `/mint_nft` - Create a new NFT\n"
                "`!my_nfts` / `/my_nfts` - View your collection\n"
                "`!nft_info <id>` - Get detailed NFT information\n"
                "`!transfer_nft <id> <user>` - Transfer to another user\n"
                "`!nft_marketplace` - Browse marketplace"
            ),
            inline=False
        )
        
        embed.add_field(
            name="💰 NFT Trading",
            value=(
                "`!list_nft <id> <price>` - List NFT for sale\n"
                "`!buy_nft <id>` - Purchase from marketplace\n"
                "`!auction_nft <id> <starting_bid>` - Start auction\n"
                "`!bid_nft <id> <amount>` - Bid on auction\n"
                "`!fusion_nft <id1> <id2>` - Fuse NFTs for rare traits"
            ),
            inline=False
        )
    
    def _add_clan_commands(self, embed):
        """Add clan commands to embed"""
        embed.add_field(
            name="🏗️ Clan Management",
            value=(
                "`!create_clan <name>` / `/create_clan` - Create new clan\n"
                "`!join_clan <name>` - Join existing clan\n"
                "`!leave_clan` - Leave current clan\n"
                "`!clan_info` - View clan information\n"
                "`!clan_members` - View all members"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎆 Clan Events & Benefits",
            value=(
                "**Events:** Trader Wars, Casino Kings, NFT Flippers\n"
                "**Benefits:** Shared bank, clan perks, group investments\n"
                "**Battles:** Compete against other clans\n"
                "**Achievements:** Clan-specific badges and rewards"
            ),
            inline=False
        )
    
    def _add_premium_commands(self, embed):
        """Add premium economy commands to embed"""
        embed.add_field(
            name="💎 Gem Economy",
            value=(
                "`!gems` / `/gems` - View gem balance\n"
                "`!daily` / `/daily` - Claim daily gems\n"
                "`!gem_shop` / `/gem_shop` - Browse gem marketplace\n"
                "`!buy_boost <type>` - Purchase boosts with gems"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🏆 Achievements & Profile",
            value=(
                "`!achievements` / `/achievements` - View achievements\n"
                "`!badges` / `/badges` - View earned badges\n"
                "`!profile` / `/profile` - Detailed user profile\n"
                "`!leaderboard_achievements` - Top achievers"
            ),
            inline=False
        )
    
    def _add_advanced_commands(self, embed):
        """Add advanced feature commands to embed"""
        embed.add_field(
            name="📰 Market Intelligence",
            value=(
                "`!stock_news <symbol>` / `/stock_news` - Latest stock news\n"
                "`!predict <symbol>` / `/predict` - AI sentiment analysis\n"
                "`!market_overview` - Global market status"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎮 Enhanced Games",
            value=(
                "`!advanced_slots` - Enhanced slot machine\n"
                "`!lottery` - Weekly lottery system\n"
                "`!tournament` - Competitive gaming events\n"
                "More advanced casino features available!"
            ),
            inline=False
        )
    
    def _add_quick_reference(self, embed):
        """Add quick reference of all commands to embed"""
        embed.add_field(
            name="💰 Basic & Economy",
            value="`!salary` `!balance` `!help` `!version` `!leaderboard`",
            inline=False
        )
        
        embed.add_field(
            name="🏦 Banking & FDs",
            value="`!dbk` `!wbk` `!dfd` `!wfd` `!fds` `!analytics`",
            inline=False
        )
        
        embed.add_field(
            name="📊 Stock Trading",
            value="`!stock` `!invest` `!sell` `!portfolio` `!autotrade`",
            inline=False
        )
        
        embed.add_field(
            name="🎰 Casino Games",
            value="`!casino` `!slots` `!dice` `!roulette` `!rps`",
            inline=False
        )
        
        # Add feature commands if available
        if self.bot and hasattr(self.bot, 'loaded_modules'):
            loaded_modules = self.bot.loaded_modules
            
            if any('nft_system' in module for module in loaded_modules):
                embed.add_field(
                    name="🎨 NFT System",
                    value="`!mint_nft` `!my_nfts` `!nft_marketplace` `!buy_nft`",
                    inline=False
                )
            
            if any('clan_integration' in module for module in loaded_modules):
                embed.add_field(
                    name="🏰 Clan System",
                    value="`!create_clan` `!join_clan` `!clan_info` `!clan_members`",
                    inline=False
                )
            
            if any('premium_economy' in module for module in loaded_modules):
                embed.add_field(
                    name="💎 Premium Features",
                    value="`!gems` `!daily` `!achievements` `!profile`",
                    inline=False
                )
        
        embed.add_field(
            name="💡 Tip",
            value="Use `/help` or `!help` for detailed information about each category!",
            inline=False
        )
    
    def _add_admin_commands(self, embed):
        """Add admin commands to embed"""
        embed.add_field(
            name="💰 Economy Management",
            value=(
                "`!give_money <user> <amount>` - Give money to user\n"
                "`!give_stock <user> <symbol> <amount>` - Give stock to user\n"
                "`/give_money` - Slash version of give money\n"
                "`/give_stock` - Slash version of give stock"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🔧 Bot Administration",
            value=(
                "Additional admin commands may be available\n"
                "Contact bot developers for advanced management"
            ),
            inline=False
        )
    
    def _count_total_commands(self):
        """Count approximate total number of available commands"""
        base_commands = 25  # Core commands always available
        if self.is_admin:
            base_commands += 5
        
        # Add feature commands based on loaded modules
        if self.bot and hasattr(self.bot, 'loaded_modules'):
            loaded_modules = self.bot.loaded_modules
            if any('nft_system' in module for module in loaded_modules):
                base_commands += 10
            if any('clan_integration' in module for module in loaded_modules):
                base_commands += 15
            if any('premium_economy' in module for module in loaded_modules):
                base_commands += 8
            if any('enhanced_games' in module or 'stock_news' in module for module in loaded_modules):
                base_commands += 12
        
        return base_commands
    
    def get_embed_old(self, page: int):
        embeds = [
            # Page 0: Basic Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Basic Commands",
                description=f"Essential commands to get started with the elite financial bot\n\n**Version:** {BOT_VERSION}\n**Owner:** {BOT_OWNER}\n**Lead Developer:** {BOT_LEAD_DEVELOPER}",
                color=discord.Color.blue()
            ).add_field(
                name="💵 Core Commands",
                value=(
                    "`!salary` / `/salary` - Claim your salary (12h cooldown, streak bonus)\n"
                    "`!balance` / `/balance` - Show your elite financial dashboard\n"
                    "`!analytics` / `/analytics` - Advanced performance analytics\n"
                    "`!help` - Show this comprehensive help menu\n"
                    "`!version` / `/version` - Show bot version and developer info\n"
                    "`!leaderboard` / `/leaderboard` - Global net worth rankings\n"
                    "`!serverleaderboard` / `/serverleaderboard` - Server-specific rankings"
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
            
            # Page 3: NFTs 26 Marketplace
            discord.Embed(
                title="🖼️ GetAlife Bot Help - NFTs 26 Marketplace",
                description="Trade, collect, and manage digital assets",
                color=discord.Color.purple()
            ).add_field(
                name="🎨 NFT Commands",
                value=(
                    "`!mint_nft` / `/mint_nft` - Mint a new NFT\n"
                    "`!my_nfts` / `/my_nfts` - View your NFT collection\n"
                    "`!nft_info <id>` / `/nft_info` - Get detailed NFT information\n"
                    "`!transfer_nft <id> <user>` - Transfer NFT to another user\n"
                    "`!nft_marketplace` - Browse the NFT marketplace"
                ),
                inline=False
            ).add_field(
                name="💰 Trading Commands",
                value=(
                    "`!list_nft <id> <price>` - List NFT for sale\n"
                    "`!buy_nft <id>` - Buy an NFT from marketplace\n"
                    "`!auction_nft <id> <starting_bid>` - Start NFT auction\n"
                    "`!bid_nft <id> <amount>` - Bid on an NFT auction\n"
                    "`!fusion_nft <id1> <id2>` - Fuse two NFTs together"
                ),
                inline=False
            ),
            # Page 4: Casino & Gambling
            discord.Embed(
                title="🎰 GetAlife Bot Help - Casino & Gambling",
                description="Bet, play, and win big in the casino!",
                color=discord.Color.red()
            ).add_field(
                name="🎲 Casino Commands",
                value=(
                    "`!casino` / `!gambling` / `!games` - Access casino games\n"
                    "`!slots` / `!slot <bet>` - Play the slot machine\n"
                    "`!dice` / `!diceroll <bet> <high/low>` - Play the dice game\n"
                    "`!roulette` / `!roul <bet> <type>` - Play roulette\n"
                    "`!rps` / `!rockpaperscissors <bet> <choice>` - Play Rock Paper Scissors\n"
                    "`!gambling_stats` / `!gamblestats` / `!casinostats` - View gambling statistics"
                ),
                inline=False
            ).add_field(
                name="🎰 Game Types",
                value=(
                    "**Slots:** Classic slot machine with multipliers\n"
                    "**Dice:** Predict high (7+) or low (6-) dice rolls\n"
                    "**Roulette:** Bet on red, black, odd, even, or numbers\n"
                    "**RPS:** Classic Rock Paper Scissors with 2x payout\n"
                    "**Blackjack:** Coming soon!"
                ),
                inline=False
            ),
            # Page 5: Social 26 Advanced Features
            discord.Embed(
                title="🌟 GetAlife Bot Help - Social 26 Advanced Features",
                description="Community features, achievements, and premium economy",
                color=discord.Color.orange()
            ).add_field(
                name="🏆 Achievement System",
                value=(
                    "`!achievements` / `/achievements` - View your achievements\n"
                    "`!badges` / `/badges` - View earned badges\n"
                    "`!leaderboard_achievements` - Top achievement holders\n"
                    "`!profile` / `/profile` - View detailed user profile"
                ),
                inline=False
            ).add_field(
                name="💎 Premium Economy",
                value=(
                    "`!gems` / `/gems` - View gem balance\n"
                    "`!daily` / `/daily` - Claim daily gems\n"
                    "`!gem_shop` / `/gem_shop` - Browse gem marketplace\n"
                    "`!buy_boost <type>` - Purchase boosts with gems"
                ),
                inline=False
            ).add_field(
                name="📰 News 26 Analysis",
                value=(
                    "`!stock_news <symbol>` / `/stock_news` - Get stock news\n"
                    "`!predict <symbol>` / `/predict` - Stock sentiment analysis\n"
                    "`!market_overview` - Global market status"
                ),
                inline=False
            ),
            # Page 6: Career System Help
            discord.Embed(
                title="💼 GetAlife Bot Help - Career System",
                description="Professional development and skill advancement",
                color=discord.Color.teal()
            ).add_field(
                name="🚀 Career Commands",
                value=(
                    "`!career` / `/career` - View career dashboard\n"
                    "`!apply_job <job_id>` - Apply for a job\n"
                    "`!work` / `/work` - Perform work tasks\n"
                    "`!skill_tree` - View available skills\n"
                    "`!upgrade_skill <skill>` - Upgrade career skills"
                ),
                inline=False
            ).add_field(
                name="🏢 Available Careers",
                value=(
                    "**Financial Analyst** - Boost trading performance\n"
                    "**Investment Banker** - Higher salary multipliers\n"
                    "**Day Trader** - Reduced trading fees\n"
                    "**Casino Manager** - Better gambling odds\n"
                    "**NFT Artist** - Create unique NFTs"
                ),
                inline=False
            ),
            # Page 7: Clan System Help
            discord.Embed(
                title="🏰 GetAlife Bot Help - Clan System",
                description="Team up with others for exclusive benefits and competitions",
                color=discord.Color.dark_blue()
            ).add_field(
                name="🏗️ Clan Management",
                value=(
                    "`!create_clan <name>` / `/create_clan` - Create a new clan\n"
                    "`!join_clan <name>` / `/join_clan` - Join an existing clan\n"
                    "`!leave_clan` / `/leave_clan` - Leave your current clan\n"
                    "`!clan_info` / `/clan_info` - View clan information\n"
                    "`!clan_members` - View all clan members"
                ),
                inline=False
            ).add_field(
                name="🎆 Clan Events",
                value=(
                    "**Trader Wars** - Highest combined stock profits\n"
                    "**Casino Kings** - Best gambling performance\n"
                    "**NFT Flippers** - Most profitable NFT trades\n"
                    "**Gem Collectors** - Daily gem claim competitions\n"
                    "**Salary Farmers** - Longest salary streaks"
                ),
                inline=False
            ).add_field(
                name="🏆 Clan Benefits",
                value=(
                    "• **Shared Bank** - Pool resources together\n"
                    "• **Clan Perks** - Exclusive bonuses and multipliers\n"
                    "• **Group Investments** - Invest as a team\n"
                    "• **Battle System** - Compete against other clans\n"
                    "• **Achievement Rewards** - Clan-specific badges"
                ),
                inline=False
            ),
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
        embed, view = await create_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

async def create_balance_embed_and_view(user_id):
    """Create balance embed and view for a user"""
    try:
        data = await get_user_data(user_id)
        
        # Calculate totals
        wallet = data.get('wallet', 0)
        bank = data.get('bank', 0)
        fd_value = sum(fd.get("amount", 0) for fd in data.get("fds", []) if not fd.get("isWithdrawn", False))
        stock_value = sum(stock.get("invested", 0) for stock in data.get("stocks", {}).values())
        net_worth = wallet + bank + fd_value + stock_value
    except ConnectionError:
        embed = discord.Embed(
            title="⚠️ Connection Error",
            description="Unable to retrieve balance information. Please try again in a moment.",
            color=discord.Color.orange()
        )
        return embed, None
    except Exception as e:
        embed = discord.Embed(
            title="❌ Balance Error",
            description="An error occurred while loading your balance. Please try again later.",
            color=discord.Color.red()
        )
        embed.set_footer(text="If this problem persists, please contact support")
        return embed, None
    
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
        """Display comprehensive interactive help menu with paginated navigation through all bot features and commands."""
        is_admin = str(ctx.author.id) in ADMIN_IDS
        view = HelpView(ctx.author.id, is_admin, bot)
        view.update_button_states()  # Initialize button states
        embed = view.get_embed(0)
        await ctx.send(embed=embed, view=view)

    @bot.tree.command(name="help", description="Display comprehensive interactive help menu with paginated navigation through all bot features")
    async def help_slash(interaction: discord.Interaction):
        """Display comprehensive interactive help menu with paginated navigation through all bot features and commands."""
        from utils.interaction_helpers import InteractionTimeout, safe_respond
        async with InteractionTimeout(interaction):
            is_admin = str(interaction.user.id) in ADMIN_IDS
            view = HelpView(interaction.user.id, is_admin, bot)
            view.update_button_states()  # Initialize button states
            embed = view.get_embed(0)
            await safe_respond(interaction, embed=embed, view=view)

    @bot.command(name="version", aliases=["v", "info", "about", "bot"])
    async def version_command(ctx):
        """Display detailed bot version, developer information, and technical specifications."""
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

    @bot.tree.command(name="version", description="Display detailed bot version, developer information, and technical specifications")
    async def version_slash(interaction: discord.Interaction):
        """Display detailed bot version, developer information, and technical specifications."""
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

    @bot.command(aliases=['bal', 'money', 'cash', 'wealth'])
    async def balance(ctx):
        """Display comprehensive financial dashboard showing wallet, bank, fixed deposits, stocks, and net worth with interactive refresh functionality."""
        embed, view = await create_balance_embed_and_view(ctx.author.id)
        if view:
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send(embed=embed)

    @bot.tree.command(name="balance", description="View your wallet and bank balances")
    async def balance_slash(interaction: discord.Interaction):
        """Display comprehensive financial dashboard showing wallet, bank, fixed deposits, stocks, and net worth with interactive refresh functionality."""
        from utils.interaction_helpers import InteractionTimeout, safe_respond
        async with InteractionTimeout(interaction):
            try:
                embed, view = await create_balance_embed_and_view(interaction.user.id)
                if view:
                    await safe_respond(interaction, embed=embed, view=view)
                else:
                    await interaction.response.send_message(embed=embed)
            except Exception as e:
                await safe_respond(interaction, content=f"❌ Error loading balance: {str(e)}", ephemeral=True)

    @bot.command(aliases=['sal', 'daily', 'claim'])
    async def salary(ctx):
        """Claim your daily salary ($1000 base) with cumulative streak bonus ($50 per day) - 12 hour cooldown."""
        user_id = ctx.author.id
        try:
            data = await get_user_data(user_id)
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
            
            success = await update_user_data(user_id, data)
            if success:
                await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")
            else:
                await ctx.send("❌ Failed to process salary claim. Please try again later.")
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to connect to database. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="❌ Salary Claim Failed",
                description="An error occurred while processing your salary claim. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)

    @bot.tree.command(name="salary", description="Claim daily salary ($1000 base + $50 streak bonus per consecutive day) with 12h cooldown")
    async def salary_slash(interaction: discord.Interaction):
        """Claim your daily salary ($1000 base) with cumulative streak bonus ($50 per day) - 12 hour cooldown."""
        from utils.interaction_helpers import InteractionTimeout, safe_respond
        async with InteractionTimeout(interaction):
            try:
                user_id = interaction.user.id
                data = await get_user_data(user_id)
                now = datetime.now(timezone.utc)

                if data['last_salary_time']:
                    try:
                        last_time = datetime.fromisoformat(data['last_salary_time'])
                        # Ensure both datetimes are timezone-naive
                        if last_time.tzinfo is not None:
                            last_time = last_time.astimezone(timezone.utc).replace(tzinfo=None)
                        if now - last_time < timedelta(hours=12):
                            remaining = timedelta(hours=12) - (now - last_time)
                            await safe_respond(interaction, content=f"You already claimed your salary. Try again in {remaining}.", ephemeral=True)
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
                await update_user_data(user_id, data)
                await safe_respond(interaction, content=f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")
            except Exception as e:
                await safe_respond(interaction, content=f"❌ Error claiming salary: {str(e)}", ephemeral=True)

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

    @bot.command(name="leaderboard", aliases=["ldb", "lb", "top", "rich"])
    async def leaderboard(ctx):
        """Display global leaderboard ranking top 10 users by total net worth (wallet + bank + FDs + stocks) with interactive navigation."""
        await send_global_leaderboard(ctx=ctx, show_buttons=True, bot_instance=bot)
        
    @bot.tree.command(name="leaderboard", description="Display global leaderboard ranking top 10 users by total net worth with interactive navigation")
    async def leaderboard_slash(interaction: discord.Interaction):
        """Display global leaderboard ranking top 10 users by total net worth (wallet + bank + FDs + stocks) with interactive navigation."""
        await interaction.response.defer()
        await send_global_leaderboard(interaction=interaction, show_buttons=True, bot_instance=bot)

    @bot.command(name="serverleaderboard", aliases=["sldb", "slb", "servertop", "guild"])
    async def server_leaderboard(ctx):
        """Display server-specific leaderboard ranking top 10 members by total net worth with interactive navigation."""
        await send_server_filtered_leaderboard( 
            guild=ctx.guild,
            send=ctx.send,
            show_buttons=True
        )
        
    @bot.tree.command(name="serverleaderboard", description="Display server-specific leaderboard ranking top 10 members by total net worth with navigation")
    async def server_leaderboard_slash(interaction: discord.Interaction):
        """Display server-specific leaderboard ranking top 10 members by total net worth with interactive navigation."""
        await interaction.response.defer()
        await send_server_filtered_leaderboard(
            guild=interaction.guild,
            send=interaction.followup.send,
            show_buttons=True
        )

    # Debug command for admins to check registered commands
    @bot.command(name="debug_commands")
    async def debug_commands(ctx):
        """Admin command to debug registered commands"""
        if str(ctx.author.id) not in ADMIN_IDS:
            return
        
        slash_commands = bot.tree.get_commands()
        prefix_commands = bot.commands
        
        embed = discord.Embed(title="🔧 Command Debug Info", color=discord.Color.blue())
        embed.add_field(
            name="📊 Command Counts",
            value=f"**Slash Commands:** {len(slash_commands)}\n**Prefix Commands:** {len(prefix_commands)}",
            inline=False
        )
        
        # Show first 10 slash commands
        slash_names = [cmd.name for cmd in slash_commands[:10]]
        embed.add_field(
            name="🔗 First 10 Slash Commands",
            value="\n".join(slash_names) if slash_names else "None",
            inline=True
        )
        
        # Show first 10 prefix commands  
        prefix_names = [cmd.name for cmd in list(prefix_commands)[:10]]
        embed.add_field(
            name="⚡ First 10 Prefix Commands",
            value="\n".join(prefix_names) if prefix_names else "None",
            inline=True
        )
        
        await ctx.send(embed=embed)
    
    @bot.tree.command(name="debug_commands", description="Admin command to debug registered commands")
    async def debug_commands_slash(interaction: discord.Interaction):
        """Admin command to debug registered commands"""
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
            return
        
        await interaction.response.defer(ephemeral=True)
        
        slash_commands = bot.tree.get_commands()
        prefix_commands = bot.commands
        
        embed = discord.Embed(title="🔧 Command Debug Info", color=discord.Color.blue())
        embed.add_field(
            name="📊 Command Counts",
            value=f"**Slash Commands:** {len(slash_commands)}\n**Prefix Commands:** {len(prefix_commands)}",
            inline=False
        )
        
        # Show first 10 slash commands
        slash_names = [cmd.name for cmd in slash_commands[:10]]
        embed.add_field(
            name="🔗 First 10 Slash Commands",
            value="\n".join(slash_names) if slash_names else "None",
            inline=True
        )
        
        # Show first 10 prefix commands  
        prefix_names = [cmd.name for cmd in list(prefix_commands)[:10]]
        embed.add_field(
            name="⚡ First 10 Prefix Commands",
            value="\n".join(prefix_names) if prefix_names else "None",
            inline=True
        )
        
        await interaction.followup.send(embed=embed)
    
    print("✅ Basic commands module loaded successfully")
