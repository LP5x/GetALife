"""
Banking and financial commands module for GetAlife Bot
Contains deposit_bank, withdraw_bank, FD commands, analytics, and leaderboard commands
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta, timezone

# Import required functions and classes from main bot
from utils.database import get_db_manager

# Initialize database manager
db_manager = get_db_manager()

# Removed synchronous wrapper functions - using direct async calls with await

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

# FD withdrawal logic
def withdraw_single_fd(user_data, fd_index, penalty_rate=0.20):
    """
    Withdraw a specific FD by index for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (success, message, fd_result or None)
    """
    now = datetime.now(timezone.utc)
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
    if isinstance(mature_time, datetime) and mature_time.tzinfo is None:
        mature_time = mature_time.replace(tzinfo=timezone.utc)
    
    # Attempt to reconstruct mature_time if missing/invalid
    if not mature_time:
        start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
        try:
            start = datetime.fromisoformat(start_str) if start_str else None
        except Exception:
            start = None
        if start and duration:
            mature_time = start + timedelta(days=duration)
            fd["matureTime"] = mature_time.isoformat()
        else:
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

def withdraw_fd(user_data, penalty_rate=0.20):
    """
    Withdraw all non-withdrawn FDs for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (total_payout, list_of_fd_results)
    """
    now = datetime.now(timezone.utc)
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
            try:
                mature_time = datetime.fromisoformat(mature_time)
            except Exception:
                mature_time = None
        
        # Attempt to reconstruct mature_time if missing/invalid
        if not mature_time:
            start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
            try:
                start = datetime.fromisoformat(start_str) if start_str else None
            except Exception:
                start = None
            if start and duration:
                mature_time = start + timedelta(days=duration)
                fd["matureTime"] = mature_time.isoformat()
            else:
                fd["isWithdrawn"] = True
                continue
        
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

async def create_fd_status_embed(user_id):
    """Create FD status embed for a user"""
    try:
        data = await db_manager.get_user_data(user_id)
        fds = data.get("fds", [])
        active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
        embed = discord.Embed(
            title="📈 Your Fixed Deposits",
            description=f"You have **{len(active_fds)}** active Fixed Deposits",
            color=discord.Color.blue() if active_fds else discord.Color.orange()
        )
    except ConnectionError:
        embed = discord.Embed(
            title="⚠️ Connection Error",
            description="Unable to retrieve Fixed Deposit information. Please try again in a moment.",
            color=discord.Color.orange()
        )
        return embed
    except Exception as e:
        embed = discord.Embed(
            title="❌ Error Loading FDs",
            description="An error occurred while loading your Fixed Deposits. Please try again later.",
            color=discord.Color.red()
        )
        embed.set_footer(text="If this problem persists, please contact support")
        return embed
    if not active_fds:
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!deposit_fd <amount> [duration]` or `!dfd <amount> [duration]` to create your first FD!",
            inline=False
        )
        return embed
    now = datetime.now(timezone.utc)
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        try:
            mature_time = datetime.fromisoformat(mature_str)
            # Keep everything timezone-aware (UTC) so it can be compared with `now`
            if mature_time.tzinfo is None:
                mature_time = mature_time.replace(tzinfo=timezone.utc)
            else:
                mature_time = mature_time.astimezone(timezone.utc)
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

# Analytics View
class AnalyticsView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh', style=discord.ButtonStyle.gray, emoji='♻️')
    async def refresh_analytics(self, interaction: discord.Interaction, button: ui.Button):
        try:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("This analytics panel is not for you!", ephemeral=True)
                return
            
            # Refresh analytics data
            data = await db_manager.get_user_data(interaction.user.id)
            analytics = data.get("analytics", {})
            
            embed = discord.Embed(
                title="📈 Advanced Analytics Dashboard",
                description="Comprehensive financial performance analysis",
                color=discord.Color.blue()
            )
            
            # Calculate various metrics
            total_earned = analytics.get("total_earned", 0)
            total_spent = analytics.get("total_spent", 0)
            trading_history = analytics.get("trading_history", [])
            
            net_profit = total_earned - total_spent
            profit_margin = (net_profit / total_earned * 100) if total_earned > 0 else 0
            
            embed.add_field(
                name="📊 Financial Overview",
                value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net Profit: ${abs(net_profit):,.2f}\n+ Total Earned: ${total_earned:,.2f}\n- Total Spent: ${total_spent:,.2f}\nProfit Margin: {profit_margin:.2f}%```",
                inline=False
            )
            
            # Recent trading activity
            if trading_history:
                recent_trades = trading_history[-5:]  # Last 5 trades
                trade_summary = "\n".join([f"{trade.get('type', 'Unknown')}: {trade.get('symbol', 'N/A')} ${trade.get('amount', 0):,.2f}" for trade in recent_trades])
            else:
                trade_summary = "No trading history available"
            
            embed.add_field(
                name="📊 Recent Activity",
                value=f"```\n{trade_summary}```",
                inline=False
            )
            
            await interaction.response.edit_message(embed=embed, view=self)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while refreshing analytics. Please try again later.", ephemeral=True)

def setup_banking_commands(bot):
    """Setup function to register all banking and financial commands"""
    
    @bot.command(aliases=['dbk', 'bankdeposit', 'bd'])
    async def deposit_bank(ctx, amount):
        """Deposit money from wallet to bank account with 1% daily interest. Supports k/m/b/t suffixes (e.g., 5k, 2.5m)."""
        try:
            parsed_amount = parse_amount(amount)
            if parsed_amount <= 0:
                await ctx.send("Amount must be positive.")
                return
        except ValueError as e:
            await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
            return
        
        try:
            data = await db_manager.get_user_data(ctx.author.id)
            if data['wallet'] < parsed_amount:
                await ctx.send(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}")
                return
            
            data['wallet'] -= parsed_amount
            data['bank'] += parsed_amount
            
            success = await db_manager.update_user_data(ctx.author.id, data)
            if success:
                await ctx.send(f"Deposited ${parsed_amount:,.2f} into bank.")
            else:
                # Rollback the changes if update failed
                await ctx.send("❌ Failed to process deposit. Please try again later.")
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to connect to database. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="❌ Transaction Failed",
                description="An error occurred while processing your deposit. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)

    @bot.command(aliases=['wbk', 'bankwithdraw', 'bw'])
    async def withdraw_bank(ctx, amount):
        """Withdraw money from bank account to wallet. Supports k/m/b/t suffixes (e.g., 5k, 2.5m)."""
        try:
            parsed_amount = parse_amount(amount)
            if parsed_amount <= 0:
                await ctx.send("Amount must be positive.")
                return
        except ValueError as e:
            await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
            return
        
        try:
            data = await db_manager.get_user_data(ctx.author.id)
            if data['bank'] < parsed_amount:
                await ctx.send(f"Insufficient bank balance. You have ${data['bank']:,.2f}")
                return
            
            data['bank'] -= parsed_amount
            data['wallet'] += parsed_amount
            
            success = await db_manager.update_user_data(ctx.author.id, data)
            if success:
                await ctx.send(f"Withdrew ${parsed_amount:,.2f} from bank to wallet.")
            else:
                # Rollback the changes if update failed
                await ctx.send("❌ Failed to process withdrawal. Please try again later.")
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to connect to database. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="❌ Transaction Failed",
                description="An error occurred while processing your withdrawal. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)

    @bot.command(aliases=['dfd', 'fd', 'fixeddeposit', 'term'])
    async def deposit_fd(ctx, amount, duration: int = 7):
        """
        Deposit money into Fixed Deposit with tiered interest rates: 5% (<30d), 7% (30-59d), 10% (60d+).
        Duration: 1-365 days (default 7). Supports k/m/b/t suffixes.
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
        
        try:
            data = await db_manager.get_user_data(ctx.author.id)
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
            
            now = datetime.now(timezone.utc)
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
            
            success = await db_manager.update_user_data(ctx.author.id, data)
            if success:
                await ctx.send(f"FD created: ${parsed_amount:,.2f} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.")
            else:
                # Rollback the changes if update failed
                await ctx.send("❌ Failed to create Fixed Deposit. Please try again later.")
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to connect to database. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="❌ FD Creation Failed",
                description="An error occurred while creating your Fixed Deposit. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)

    @bot.command(aliases=['wfd', 'fdwithdraw', 'fdw'])
    async def withdraw_fd(ctx, fd_number: int = None):
        """Withdraw Fixed Deposit by number (see !fd_status for list) or all FDs if no number specified. Early withdrawal incurs 20% penalty."""
        data = await db_manager.get_user_data(ctx.author.id)
        fds = data.get("fds", [])
        active_fds = [i for i, fd in enumerate(fds) if not fd.get("isWithdrawn", False)]
        
        if not active_fds:
            await ctx.send("You have no active FDs to withdraw.")
            return
        
        if fd_number is None:
            # Withdraw all FDs
            total_payout, fd_results = withdraw_fd(data)
            await db_manager.update_user_data(ctx.author.id, data)
            
            if not fd_results:
                await ctx.send("No FDs were available for withdrawal.")
                return
            
            msg = f"Withdrew all FDs! Total payout: ${total_payout:,.2f}\n"
            for i, result in enumerate(fd_results):
                fd = result["fd"]
                payout = result["payout"]
                penalty_applied = result["penalty_applied"]
                penalty_amount = result["penalty_amount"]
                
                if penalty_applied:
                    msg += f"FD#{i+1}: ${fd['amount']:.2f} → ${payout:.2f} (Early withdrawal penalty: ${penalty_amount:.2f})\n"
                else:
                    msg += f"FD#{i+1}: ${fd['amount']:.2f} → ${payout:.2f} (Matured)\n"
            
            await ctx.send(msg)
        else:
            # Withdraw specific FD
            if fd_number < 1 or fd_number > len(active_fds):
                await ctx.send(f"Invalid FD number. You have {len(active_fds)} active FDs.")
                return
            
            fd_index = active_fds[fd_number - 1]  # Convert to 0-based index
            success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
            
            if not success:
                await ctx.send(error_msg)
                return
            
            await db_manager.update_user_data(ctx.author.id, data)
            
            fd = fd_result["fd"]
            payout = fd_result["payout"]
            penalty_applied = fd_result["penalty_applied"]
            penalty_amount = fd_result["penalty_amount"]
            
            if penalty_applied:
                msg = f"FD#{fd_number}: ${fd['amount']:.2f} → ${payout:.2f} (Early withdrawal penalty: ${penalty_amount:.2f})"
            else:
                msg = f"FD#{fd_number}: ${fd['amount']:.2f} → ${payout:.2f} (Matured)"
            
            await ctx.send(msg)

    @bot.command(aliases=['fds'])
    async def fd_status(ctx):
        """Display detailed status of all active Fixed Deposits showing amounts, interest rates, duration, and time remaining until maturity."""
        embed = await create_fd_status_embed(ctx.author.id)
        await ctx.send(embed=embed)

    @bot.command(name="analytics", aliases=["stats", "performance"])
    async def analytics_command(ctx):
        """Display comprehensive financial analytics dashboard with net profit calculations, trading history, and performance metrics."""
        try:
            data = await db_manager.get_user_data(ctx.author.id)
            analytics = data.get("analytics", {})
            
            embed = discord.Embed(
                title="📈 Advanced Analytics Dashboard",
                description="Comprehensive financial performance analysis",
                color=discord.Color.blue()
            )
            
            # Calculate various metrics
            total_earned = analytics.get("total_earned", 0)
            total_spent = analytics.get("total_spent", 0)
            trading_history = analytics.get("trading_history", [])
            
            net_profit = total_earned - total_spent
            profit_margin = (net_profit / total_earned * 100) if total_earned > 0 else 0
            
            embed.add_field(
                name="📊 Financial Overview",
                value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net Profit: ${abs(net_profit):,.2f}\n+ Total Earned: ${total_earned:,.2f}\n- Total Spent: ${total_spent:,.2f}\nProfit Margin: {profit_margin:.2f}%```",
                inline=False
            )
            
            # Recent trading activity
            if trading_history:
                recent_trades = trading_history[-5:]  # Last 5 trades
                trade_summary = "\n".join([f"{trade.get('type', 'Unknown')}: {trade.get('symbol', 'N/A')} ${trade.get('amount', 0):,.2f}" for trade in recent_trades])
            else:
                trade_summary = "No trading history available"
            
            embed.add_field(
                name="📊 Recent Activity",
                value=f"```\n{trade_summary}```",
                inline=False
            )
            
            view = AnalyticsView(ctx.author.id)
            await ctx.send(embed=embed, view=view)
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to retrieve analytics data. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="❌ Analytics Error",
                description="An error occurred while loading your analytics. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)

    # Slash command versions
    @bot.tree.command(name="deposit_bank", description="Deposit money from wallet to bank with 1% daily interest")
    @app_commands.describe(amount="Amount to deposit (supports decimal values)")
    async def deposit_bank_slash(interaction: discord.Interaction, amount: float):
        try:
            data = await db_manager.get_user_data(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            data['wallet'] -= amount
            data['bank'] += amount
            success = await db_manager.update_user_data(interaction.user.id, data)
            if success:
                await interaction.response.send_message(f"Deposited ${amount} into bank.", ephemeral=True)
            else:
                await interaction.response.send_message("❌ Failed to process deposit. Please try again later.", ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while processing your deposit. Please try again later.", ephemeral=True)

    @bot.tree.command(name="withdraw_bank", description="Withdraw money from bank account to wallet")
    @app_commands.describe(amount="Amount to withdraw (supports decimal values)")
    async def withdraw_bank_slash(interaction: discord.Interaction, amount: float):
        try:
            data = await db_manager.get_user_data(interaction.user.id)
            if data['bank'] < amount:
                await interaction.response.send_message(f"Insufficient bank balance. You have ${data['bank']:,.2f}", ephemeral=True)
                return
            data['bank'] -= amount
            data['wallet'] += amount
            success = await db_manager.update_user_data(interaction.user.id, data)
            if success:
                await interaction.response.send_message(f"Withdrew ${amount} from bank to wallet.", ephemeral=True)
            else:
                await interaction.response.send_message("❌ Failed to process withdrawal. Please try again later.", ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while processing your withdrawal. Please try again later.", ephemeral=True)

    @bot.tree.command(name="deposit_fd", description="Create Fixed Deposit with tiered interest: 5% (<30d), 7% (30-59d), 10% (60d+)")
    @app_commands.describe(amount="Amount to deposit in FD (supports decimal values)", duration="Duration in days (1-365, default 7)")
    async def deposit_fd_slash(interaction: discord.Interaction, amount: float, duration: int = 7):
        """
        Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
        """
        try:
            data = await db_manager.get_user_data(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}", ephemeral=True)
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
            
            now = datetime.now(timezone.utc)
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
            success = await db_manager.update_user_data(interaction.user.id, data)
            if success:
                await interaction.response.send_message(f"FD created: ${amount:,.2f} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.", ephemeral=True)
            else:
                await interaction.response.send_message("❌ Failed to create Fixed Deposit. Please try again later.", ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while creating your Fixed Deposit. Please try again later.", ephemeral=True)

    @bot.tree.command(name="withdraw_fd", description="Withdraw Fixed Deposit by number (early withdrawal has 20% penalty)")
    @app_commands.describe(fd_number="FD number to withdraw (see /fd_status for list, omit to see options)")
    async def withdraw_fd_slash(interaction: discord.Interaction, fd_number: int = None):
        try:
            data = await db_manager.get_user_data(interaction.user.id)
            fds = data.get("fds", [])
            active_fds = [i for i, fd in enumerate(fds) if not fd.get("isWithdrawn", False)]
            
            if not active_fds:
                await interaction.response.send_message("You have no active FDs to withdraw.", ephemeral=True)
                return
            
            if fd_number is None:
                # Show FD list for selection
                msg = "**Your Active FDs:**\n"
                now = datetime.now(timezone.utc)
                for i, fd_idx in enumerate(active_fds):
                    fd = fds[fd_idx]
                    amount = fd.get("amount", 0)
                    duration = fd.get("duration", 7)
                    rate = fd.get("interestRate", 0.05)
                    mature_str = fd.get("matureTime")
                    try:
                        mature_time = datetime.fromisoformat(mature_str)
                        if mature_time.tzinfo is None:
                            mature_time = mature_time.replace(tzinfo=timezone.utc)
                        else:
                            mature_time = mature_time.astimezone(timezone.utc)
                        days_left = max(0, (mature_time - now).days)
                        status = "Matured" if now >= mature_time else f"{days_left}d left"
                        msg += f"FD#{i+1}: ${amount:.2f} | {duration}d @ {rate*100:.2f}%/d | {status}\n"
                    except:
                        msg += f"FD#{i+1}: ${amount:.2f} | Legacy FD\n"
                msg += "\nTo withdraw, use: /withdraw_fd fd_number:<number> (e.g. /withdraw_fd fd_number:2)"
                await interaction.response.send_message(msg, ephemeral=True)
                return
            
            # Withdraw specific FD
            if fd_number < 1 or fd_number > len(active_fds):
                await interaction.response.send_message(f"Invalid FD number. You have {len(active_fds)} active FDs.", ephemeral=True)
                return
            
            fd_index = active_fds[fd_number - 1]  # Convert to 0-based index
            success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
            
            if not success:
                await interaction.response.send_message(error_msg, ephemeral=True)
                return
            
            update_success = await db_manager.update_user_data(interaction.user.id, data)
            if not update_success:
                await interaction.response.send_message("❌ Failed to process FD withdrawal. Please try again later.", ephemeral=True)
                return
            
            fd = fd_result["fd"]
            payout = fd_result["payout"]
            penalty_applied = fd_result["penalty_applied"]
            penalty_amount = fd_result["penalty_amount"]
            
            if penalty_applied:
                msg = f"FD#{fd_number}: ${fd['amount']:.2f} → ${payout:.2f} (Early withdrawal penalty: ${penalty_amount:.2f})"
            else:
                msg = f"FD#{fd_number}: ${fd['amount']:.2f} → ${payout:.2f} (Matured)"
            
            await interaction.response.send_message(msg, ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while processing your FD withdrawal. Please try again later.", ephemeral=True)

    @bot.tree.command(name="fd_status", description="Display detailed status of all active Fixed Deposits with maturity times and expected payouts")
    async def fd_status_slash(interaction: discord.Interaction):
        try:
            embed = await create_fd_status_embed(interaction.user.id)
            embed.set_footer(text="Use /withdraw_fd <number> to withdraw a specific FD • Use /deposit_fd to create new FDs")
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while loading your FD status. Please try again later.", ephemeral=True)

    @bot.tree.command(name="analytics", description="Display comprehensive financial analytics with profit/loss, trading history, and performance data")
    async def analytics_slash(interaction: discord.Interaction):
        """Show detailed analytics and performance metrics"""
        try:
            data = await db_manager.get_user_data(interaction.user.id)
            analytics = data.get("analytics", {})
            
            embed = discord.Embed(
                title="📈 Advanced Analytics Dashboard",
                description="Comprehensive financial performance analysis",
                color=discord.Color.blue()
            )
            
            # Calculate various metrics
            total_earned = analytics.get("total_earned", 0)
            total_spent = analytics.get("total_spent", 0)
            trading_history = analytics.get("trading_history", [])
            
            net_profit = total_earned - total_spent
            profit_margin = (net_profit / total_earned * 100) if total_earned > 0 else 0
            
            embed.add_field(
                name="📊 Financial Overview",
                value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net Profit: ${abs(net_profit):,.2f}\n+ Total Earned: ${total_earned:,.2f}\n- Total Spent: ${total_spent:,.2f}\nProfit Margin: {profit_margin:.2f}%```",
                inline=False
            )
            
            # Recent trading activity
            if trading_history:
                recent_trades = trading_history[-5:]  # Last 5 trades
                trade_summary = "\n".join([f"{trade.get('type', 'Unknown')}: {trade.get('symbol', 'N/A')} ${trade.get('amount', 0):,.2f}" for trade in recent_trades])
            else:
                trade_summary = "No trading history available"
            
            embed.add_field(
                name="📊 Recent Activity",
                value=f"```\n{trade_summary}```",
                inline=False
            )
            
            view = AnalyticsView(interaction.user.id)
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while loading your analytics. Please try again later.", ephemeral=True)

    print("✅ Banking commands module loaded successfully")