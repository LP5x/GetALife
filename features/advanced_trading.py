"""
Advanced Trading Features for GetAlife Bot
Includes backtesting, analytics, and moderation tools
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
import aiohttp
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random
import asyncio
import numpy as np

class BacktestingSystem:
    """Backtesting system for trading strategies"""
    
    def __init__(self, bot, finnhub_api_key):
        self.bot = bot
        self.finnhub_api_key = finnhub_api_key
    
    async def backtest_strategy(self, symbol: str, strategy: str, days: int) -> Dict:
        """Run a backtest simulation"""
        try:
            # For demo purposes, we'll simulate historical data
            # In production, you'd fetch real historical data
            
            # Simulate price movements
            initial_price = 100
            prices = [initial_price]
            
            for i in range(days):
                # Random walk with slight upward bias
                change = random.normalvariate(0.001, 0.02)  # 0.1% average daily return, 2% volatility
                new_price = prices[-1] * (1 + change)
                prices.append(max(new_price, 1))  # Prevent negative prices
            
            # Run strategy simulation
            if strategy == "momentum":
                return await self.simulate_momentum_strategy(prices, symbol, days)
            elif strategy == "mean_reversion":
                return await self.simulate_mean_reversion_strategy(prices, symbol, days)
            elif strategy == "breakout":
                return await self.simulate_breakout_strategy(prices, symbol, days)
            else:
                return {"error": "Unknown strategy"}
                
        except Exception as e:
            return {"error": str(e)}
    
    async def simulate_momentum_strategy(self, prices: List[float], symbol: str, days: int) -> Dict:
        """Simulate momentum strategy"""
        trades = []
        position = 0
        cash = 10000  # Starting capital
        
        for i in range(5, len(prices)):  # Start after 5 days for moving average
            # Simple momentum: buy if price > 5-day MA, sell if below
            ma5 = sum(prices[i-5:i]) / 5
            current_price = prices[i]
            
            if current_price > ma5 * 1.02 and position == 0:  # Buy signal
                position = cash / current_price
                cash = 0
                trades.append({
                    'day': i,
                    'action': 'BUY',
                    'price': current_price,
                    'shares': position
                })
            elif current_price < ma5 * 0.98 and position > 0:  # Sell signal
                cash = position * current_price
                trades.append({
                    'day': i,
                    'action': 'SELL',
                    'price': current_price,
                    'shares': position
                })
                position = 0
        
        # Final position value
        final_value = cash + (position * prices[-1])
        return_pct = ((final_value - 10000) / 10000) * 100
        
        win_trades = len([t for i, t in enumerate(trades) if i % 2 == 1 and t['price'] > trades[i-1]['price']])
        total_trades = len(trades) // 2
        win_rate = (win_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'strategy': 'Momentum',
            'symbol': symbol,
            'days': days,
            'total_return': return_pct,
            'final_value': final_value,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'max_drawdown': self.calculate_drawdown(prices, trades),
            'trades': trades[-10:]  # Last 10 trades
        }
    
    async def simulate_mean_reversion_strategy(self, prices: List[float], symbol: str, days: int) -> Dict:
        """Simulate mean reversion strategy"""
        trades = []
        position = 0
        cash = 10000
        
        for i in range(20, len(prices)):  # Start after 20 days for statistics
            # Mean reversion: buy if 2 std devs below 20-day MA, sell if above
            ma20 = sum(prices[i-20:i]) / 20
            std_dev = np.std(prices[i-20:i])
            current_price = prices[i]
            
            if current_price < ma20 - (2 * std_dev) and position == 0:  # Buy signal
                position = cash / current_price
                cash = 0
                trades.append({
                    'day': i,
                    'action': 'BUY',
                    'price': current_price,
                    'shares': position
                })
            elif current_price > ma20 + (std_dev) and position > 0:  # Sell signal
                cash = position * current_price
                trades.append({
                    'day': i,
                    'action': 'SELL',
                    'price': current_price,
                    'shares': position
                })
                position = 0
        
        final_value = cash + (position * prices[-1])
        return_pct = ((final_value - 10000) / 10000) * 100
        
        win_trades = len([t for i, t in enumerate(trades) if i % 2 == 1 and t['price'] > trades[i-1]['price']])
        total_trades = len(trades) // 2
        win_rate = (win_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'strategy': 'Mean Reversion',
            'symbol': symbol,
            'days': days,
            'total_return': return_pct,
            'final_value': final_value,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'max_drawdown': self.calculate_drawdown(prices, trades),
            'trades': trades[-10:]
        }
    
    async def simulate_breakout_strategy(self, prices: List[float], symbol: str, days: int) -> Dict:
        """Simulate breakout strategy"""
        trades = []
        position = 0
        cash = 10000
        
        for i in range(10, len(prices)):
            # Breakout: buy if price breaks 10-day high, sell if breaks 10-day low
            high_10 = max(prices[i-10:i])
            low_10 = min(prices[i-10:i])
            current_price = prices[i]
            
            if current_price > high_10 * 1.01 and position == 0:  # Buy signal
                position = cash / current_price
                cash = 0
                trades.append({
                    'day': i,
                    'action': 'BUY',
                    'price': current_price,
                    'shares': position
                })
            elif current_price < low_10 * 0.99 and position > 0:  # Sell signal
                cash = position * current_price
                trades.append({
                    'day': i,
                    'action': 'SELL',
                    'price': current_price,
                    'shares': position
                })
                position = 0
        
        final_value = cash + (position * prices[-1])
        return_pct = ((final_value - 10000) / 10000) * 100
        
        win_trades = len([t for i, t in enumerate(trades) if i % 2 == 1 and t['price'] > trades[i-1]['price']])
        total_trades = len(trades) // 2
        win_rate = (win_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'strategy': 'Breakout',
            'symbol': symbol,
            'days': days,
            'total_return': return_pct,
            'final_value': final_value,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'max_drawdown': self.calculate_drawdown(prices, trades),
            'trades': trades[-10:]
        }
    
    def calculate_drawdown(self, prices: List[float], trades: List[Dict]) -> float:
        """Calculate maximum drawdown"""
        if not trades:
            return 0
        
        portfolio_values = []
        cash = 10000
        position = 0
        
        trade_idx = 0
        for i, price in enumerate(prices):
            if trade_idx < len(trades) and trades[trade_idx]['day'] == i:
                trade = trades[trade_idx]
                if trade['action'] == 'BUY':
                    position = cash / price
                    cash = 0
                else:
                    cash = position * price
                    position = 0
                trade_idx += 1
            
            portfolio_value = cash + (position * price)
            portfolio_values.append(portfolio_value)
        
        if not portfolio_values:
            return 0
        
        peak = portfolio_values[0]
        max_drawdown = 0
        
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown * 100

class TradingModerationSystem:
    """Trading moderation and emergency controls"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.trading_enabled = True
        self.emergency_log = []
    
    async def emergency_stop(self, admin_id: str, reason: str = "Emergency stop"):
        """Stop all trading activities"""
        self.trading_enabled = False
        
        # Log the emergency stop
        self.emergency_log.append({
            'action': 'EMERGENCY_STOP',
            'admin_id': admin_id,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Notify all guilds
        embed = discord.Embed(
            title="🚨 TRADING EMERGENCY STOP",
            description=f"All trading has been suspended.\n\n**Reason:** {reason}",
            color=discord.Color.red()
        )
        embed.add_field(
            name="⚠️ Notice",
            value="Trading will remain suspended until manually resumed by administrators.",
            inline=False
        )
        
        for guild in self.bot.guilds:
            # Find a general channel to send the announcement
            for channel in guild.text_channels:
                if channel.name in ['general', 'announcements', 'trading']:
                    try:
                        await channel.send(embed=embed)
                        break
                    except:
                        continue
    
    async def resume_trading(self, admin_id: str):
        """Resume trading activities"""
        self.trading_enabled = True
        
        # Log the resume
        self.emergency_log.append({
            'action': 'TRADING_RESUMED',
            'admin_id': admin_id,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Notify all guilds
        embed = discord.Embed(
            title="✅ TRADING RESUMED",
            description="Trading activities have been restored to normal operation.",
            color=discord.Color.green()
        )
        
        for guild in self.bot.guilds:
            for channel in guild.text_channels:
                if channel.name in ['general', 'announcements', 'trading']:
                    try:
                        await channel.send(embed=embed)
                        break
                    except:
                        continue
    
    def is_trading_enabled(self) -> bool:
        """Check if trading is currently enabled"""
        return self.trading_enabled

class ConfigurationSystem:
    """Dynamic configuration management"""
    
    def __init__(self, db_ref):
        self.db = db_ref
        self.config_file = os.path.join('data', 'bot_config.json')
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        default_config = {
            'cooldowns': {
                'salary': 12,  # hours
                'daily_gems': 24,  # hours
                'lottery_draw': 24  # hours
            },
            'limits': {
                'max_investment': 1000000,  # $1M
                'max_fd_duration': 365,  # days
                'max_casino_bet': 100000,  # $100K
                'max_nft_price': 500000  # $500K
            },
            'rates': {
                'fd_rate_short': 0.05,  # <30 days
                'fd_rate_medium': 0.07,  # 30-59 days
                'fd_rate_long': 0.10,  # 60+ days
                'bank_interest': 0.01  # daily
            },
            'features': {
                'auto_trading': True,
                'nft_system': True,
                'casino': True,
                'lottery': True,
                'copy_trading': True
            },
            'emergency': {
                'trading_suspended': False,
                'maintenance_mode': False
            }
        }
        
        os.makedirs('data', exist_ok=True)
        if not os.path.exists(self.config_file):
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
        
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except:
            self.config = default_config
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get_config(self, key: str, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_config(self, key: str, value):
        """Set configuration value"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self.save_config()

def setup_advanced_trading(bot, get_user_data_func, update_user_data_func, db_ref, finnhub_api_key):
    """Setup advanced trading features"""
    
    # Initialize systems
    backtest_system = BacktestingSystem(bot, finnhub_api_key)
    moderation_system = TradingModerationSystem(bot, db_ref)
    config_system = ConfigurationSystem(db_ref)
    
    @bot.tree.command(name="backtest", description="Backtest a trading strategy")
    @app_commands.describe(
        symbol="Stock symbol (e.g., AAPL)",
        strategy="Strategy type: momentum, mean_reversion, or breakout",
        days="Number of days to backtest (default: 30)"
    )
    async def backtest(interaction: discord.Interaction, symbol: str, strategy: str, days: Optional[int] = 30):
        """Backtest trading strategies"""
        await interaction.response.defer()
        
        try:
            symbol = symbol.upper().strip()
            strategy = strategy.lower().strip()
            
            if strategy not in ['momentum', 'mean_reversion', 'breakout']:
                await interaction.followup.send("❌ Strategy must be 'momentum', 'mean_reversion', or 'breakout'!")
                return
            
            if days < 10 or days > 365:
                await interaction.followup.send("❌ Days must be between 10 and 365!")
                return
            
            # Run backtest
            results = await backtest_system.backtest_strategy(symbol, strategy, days)
            
            if 'error' in results:
                await interaction.followup.send(f"❌ Backtest failed: {results['error']}")
                return
            
            # Create results embed
            color = discord.Color.green() if results['total_return'] > 0 else discord.Color.red()
            
            embed = discord.Embed(
                title=f"📊 Backtest Results: {results['strategy']}",
                description=f"**Symbol:** {symbol} | **Period:** {days} days",
                color=color
            )
            
            embed.add_field(
                name="💰 Performance",
                value=(
                    f"**Total Return:** {results['total_return']:+.2f}%\n"
                    f"**Final Value:** ${results['final_value']:,.2f}\n"
                    f"**Starting Capital:** $10,000"
                ),
                inline=True
            )
            
            embed.add_field(
                name="📈 Trading Stats",
                value=(
                    f"**Total Trades:** {results['total_trades']}\n"
                    f"**Win Rate:** {results['win_rate']:.1f}%\n"
                    f"**Max Drawdown:** {results['max_drawdown']:.2f}%"
                ),
                inline=True
            )
            
            # Recent trades summary
            if results['trades']:
                recent_trades = results['trades'][-5:]  # Last 5 trades
                trade_summary = []
                for trade in recent_trades:
                    emoji = "🟢" if trade['action'] == 'BUY' else "🔴"
                    trade_summary.append(f"{emoji} Day {trade['day']}: {trade['action']} @ ${trade['price']:.2f}")
                
                embed.add_field(
                    name="📝 Recent Trades",
                    value="\n".join(trade_summary),
                    inline=False
                )
            
            embed.add_field(
                name="⚠️ Disclaimer",
                value="Backtest results are based on simulated data and do not guarantee future performance.",
                inline=False
            )
            
            embed.set_footer(text=f"Strategy: {results['strategy']} | Simulated over {days} days")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            await interaction.followup.send(f"❌ Error running backtest: {str(e)}")
    
    @bot.tree.command(name="emergency_stop", description="[Admin] Emergency stop all trading")
    @app_commands.describe(reason="Reason for emergency stop")
    async def emergency_stop(interaction: discord.Interaction, reason: Optional[str] = "Emergency stop"):
        """Emergency stop trading"""
        ADMIN_IDS = ["727786733500104715", "767963902649958400"]
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
            return
        
        try:
            await moderation_system.emergency_stop(str(interaction.user.id), reason)
            
            embed = discord.Embed(
                title="🚨 Emergency Stop Activated",
                description=f"All trading has been suspended by {interaction.user.mention}",
                color=discord.Color.red()
            )
            embed.add_field(name="Reason", value=reason, inline=False)
            embed.add_field(name="Time", value=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), inline=False)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error activating emergency stop: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="resume_trading", description="[Admin] Resume trading activities")
    async def resume_trading(interaction: discord.Interaction):
        """Resume trading after emergency stop"""
        ADMIN_IDS = ["727786733500104715", "767963902649958400"]
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
            return
        
        try:
            await moderation_system.resume_trading(str(interaction.user.id))
            
            embed = discord.Embed(
                title="✅ Trading Resumed",
                description=f"Trading activities have been resumed by {interaction.user.mention}",
                color=discord.Color.green()
            )
            embed.add_field(name="Time", value=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), inline=False)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error resuming trading: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="config", description="View or modify bot configuration")
    @app_commands.describe(
        category="Configuration category to view",
        setting="Specific setting to modify (admin only)",
        value="New value for the setting (admin only)"
    )
    async def config(interaction: discord.Interaction, category: str, setting: Optional[str] = None, value: Optional[str] = None):
        """Configuration management"""
        try:
            category = category.lower()
            
            # Check if user is admin for modifications
            ADMIN_IDS = ["727786733500104715", "767963902649958400"]
            is_admin = str(interaction.user.id) in ADMIN_IDS
            
            if setting and value and not is_admin:
                await interaction.response.send_message("❌ Only administrators can modify configuration.", ephemeral=True)
                return
            
            if category not in ['cooldowns', 'limits', 'rates', 'features', 'emergency']:
                await interaction.response.send_message("❌ Category must be: cooldowns, limits, rates, features, or emergency", ephemeral=True)
                return
            
            # If modifying a setting
            if setting and value and is_admin:
                try:
                    # Try to convert value to appropriate type
                    if value.lower() in ['true', 'false']:
                        new_value = value.lower() == 'true'
                    elif value.replace('.', '').isdigit():
                        new_value = float(value) if '.' in value else int(value)
                    else:
                        new_value = value
                    
                    config_system.set_config(f"{category}.{setting}", new_value)
                    
                    await interaction.response.send_message(
                        f"✅ Configuration updated: `{category}.{setting}` = `{new_value}`",
                        ephemeral=True
                    )
                    return
                    
                except Exception as e:
                    await interaction.response.send_message(f"❌ Error updating configuration: {str(e)}", ephemeral=True)
                    return
            
            # Display configuration
            config_data = config_system.get_config(category, {})
            
            if not config_data:
                await interaction.response.send_message(f"❌ No configuration found for category: {category}", ephemeral=True)
                return
            
            embed = discord.Embed(
                title=f"⚙️ Configuration: {category.title()}",
                description=f"Current settings for {category}",
                color=discord.Color.blue()
            )
            
            for key, value in config_data.items():
                embed.add_field(
                    name=f"`{key}`",
                    value=f"`{value}`",
                    inline=True
                )
            
            if is_admin:
                embed.add_field(
                    name="💡 Admin Commands",
                    value=f"Use `/config {category} <setting> <value>` to modify settings",
                    inline=False
                )
            
            embed.set_footer(text="Configuration data is updated in real-time")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error accessing configuration: {str(e)}", ephemeral=True)
    
    # Prefix command versions
    @bot.command(name="backtest")
    async def backtest_prefix(ctx, symbol: str = None, strategy: str = None, days: int = 30):
        """Prefix version of backtest command"""
        if not symbol or not strategy:
            await ctx.send("❌ Usage: `!backtest <symbol> <strategy> [days]`\nStrategies: momentum, mean_reversion, breakout")
            return
        
        try:
            symbol = symbol.upper().strip()
            strategy = strategy.lower().strip()
            
            if strategy not in ['momentum', 'mean_reversion', 'breakout']:
                await ctx.send("❌ Strategy must be 'momentum', 'mean_reversion', or 'breakout'")
                return
            
            # Run backtest
            results = await backtest_system.backtest_strategy(symbol, strategy, days)
            
            if 'error' in results:
                await ctx.send(f"❌ Backtest failed: {results['error']}")
                return
            
            embed = discord.Embed(
                title=f"📊 Backtest: {results['strategy']} - {symbol}",
                color=discord.Color.green() if results['total_return'] > 0 else discord.Color.red()
            )
            
            embed.add_field(
                name="📈 Results",
                value=(
                    f"**Return:** {results['total_return']:+.2f}%\n"
                    f"**Trades:** {results['total_trades']}\n"
                    f"**Win Rate:** {results['win_rate']:.1f}%\n"
                    f"**Max Drawdown:** {results['max_drawdown']:.2f}%"
                ),
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Error running backtest: {str(e)}")
    
    return {
        'backtest_system': backtest_system,
        'moderation_system': moderation_system,
        'config_system': config_system
    }

