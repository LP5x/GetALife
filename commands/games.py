"""
Gaming commands module for GetAlife Bot
Contains casino, slots, dice, roulette, RPS commands and gambling statistics
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timezone, timedelta
import random
import asyncio

# Import required functions and classes from main bot
from utils.database import get_db_manager

# Initialize database manager
db_manager = get_db_manager()

# Compatibility wrapper functions for existing code
async def get_user_data(user_id):
    """Compatibility wrapper for get_user_data"""
    return await db_manager.get_user_data(user_id)

async def update_user_data(user_id, user_data):
    """Async wrapper for update_user_data"""
    return await db_manager.update_user_data(user_id, user_data)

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

class RPSGame:
    """Rock Paper Scissors game class with proper game logic and Discord integration"""
    
    def __init__(self, player_id: int, bet_amount: float, player_choice: str):
        self.player_id = player_id
        self.bet_amount = bet_amount
        self.player_choice = player_choice.lower()
        self.computer_choice = None
        self.result = None
        self.payout = 0
        
        # Choice emojis for display
        self.choice_emojis = {
            'rock': '🪨',
            'paper': '📄', 
            'scissors': '✂️'
        }
    
    def play(self) -> dict:
        """Play the RPS game and return result"""
        # Computer makes random choice
        choices = ['rock', 'paper', 'scissors']
        self.computer_choice = random.choice(choices)
        
        # Determine winner
        if self.player_choice == self.computer_choice:
            self.result = "tie"
            self.payout = self.bet_amount  # Refund bet
        elif (
            (self.player_choice == "rock" and self.computer_choice == "scissors") or
            (self.player_choice == "paper" and self.computer_choice == "rock") or
            (self.player_choice == "scissors" and self.computer_choice == "paper")
        ):
            self.result = "win"
            self.payout = self.bet_amount * 2  # Win pays 2x
        else:
            self.result = "lose"
            self.payout = 0  # Lose everything
        
        return {
            "player_choice": self.player_choice,
            "computer_choice": self.computer_choice,
            "result": self.result,
            "bet_amount": self.bet_amount,
            "payout": self.payout,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    def get_result_embed(self) -> discord.Embed:
        """Create Discord embed for game results"""
        if self.result == "win":
            color = discord.Color.green()
            title = "🎉 You Win!"
        elif self.result == "tie":
            color = discord.Color.gold()
            title = "🤝 It's a Tie!"
        else:
            color = discord.Color.red()
            title = "💸 You Lose!"
        
        embed = discord.Embed(title=title, color=color)
        
        # Show choices with emojis
        player_emoji = self.choice_emojis.get(self.player_choice, self.player_choice)
        computer_emoji = self.choice_emojis.get(self.computer_choice, self.computer_choice)
        
        embed.add_field(
            name="✂️ Game Result",
            value=f"**You:** {player_emoji} {self.player_choice.title()}\n**Computer:** {computer_emoji} {self.computer_choice.title()}",
            inline=False
        )
        
        # Show payout information
        if self.result == "win":
            profit = self.payout - self.bet_amount
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${self.bet_amount:,.2f}\n**Won:** ${self.payout:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        elif self.result == "tie":
            embed.add_field(
                name="🤝 Refund",
                value=f"**Bet:** ${self.bet_amount:,.2f}\n**Refunded:** ${self.payout:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${self.bet_amount:,.2f}\n**Lost:** ${self.bet_amount:,.2f}",
                inline=True
            )
        
        return embed

def setup_gaming_commands(bot):
    """Setup function to register all gaming commands"""
    
    @bot.command(name="casino", aliases=["gambling", "games", "lobby", "bet"])
    async def casino_command(ctx):
        """Access the elite casino and gaming lounge with statistics dashboard and game information."""
        try:
            data = await get_user_data(ctx.author.id)
            gambling_stats = data.get("gambling", {})
        except ConnectionError:
            embed = discord.Embed(
                title="⚠️ Connection Error",
                description="Unable to connect to database. Please try again in a moment.",
                color=discord.Color.orange()
            )
            await ctx.send(embed=embed)
            return
        except Exception as e:
            embed = discord.Embed(
                title="❌ Casino Error",
                description="An error occurred while loading casino data. Please try again later.",
                color=discord.Color.red()
            )
            embed.set_footer(text="If this problem persists, please contact support")
            await ctx.send(embed=embed)
            return
        
        embed = discord.Embed(
            title="🎰 Elite Casino & Gaming Lounge",
            description="Test your luck and win big! 🍀",
            color=discord.Color.red()
        )
        
        embed.add_field(
            name="🎯 Your Stats",
            value=f"```yaml\nGames Played: {gambling_stats.get('games_played', 0)}\nTotal Won: ${gambling_stats.get('total_won', 0):,.2f}\nTotal Lost: ${gambling_stats.get('total_lost', 0):,.2f}\nNet P&L: ${gambling_stats.get('total_won', 0) - gambling_stats.get('total_lost', 0):,.2f}```",
            inline=False
        )
        
        embed.add_field(
            name="🎲 Available Games",
            value=(
                "🎰 `!slots <bet>` - Classic slot machine\n"
                "🎲 `!dice <bet> <high/low>` - Dice prediction game\n"
                "🎯 `!roulette <bet> <type>` - Roulette wheel\n"
                "✂️ `!rps <bet> <choice>` - Rock Paper Scissors\n"
                "🃏 `!blackjack <bet>` - Coming soon!\n"
                "🐎 `!horserace <bet>` - Coming soon!"
            ),
            inline=False
        )
        
        embed.set_footer(text="Gamble responsibly! Set limits and know when to stop.")
        await ctx.send(embed=embed)

    @bot.command(name="slots", aliases=["slot", "slotmachine", "spin"])
    async def slots_command(ctx, bet: str = None):
        """Play the slot machine with varying multipliers (min bet $10). Supports k/m/b/t suffixes. Features progressive jackpots."""
        if not bet:
            await ctx.send("❌ Usage: `!slots <bet>`\nExample: `!slots 100` or `!slots 5k`")
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 10:
                await ctx.send("🎰 Minimum bet is $10!")
                return
            
            try:
                data = await get_user_data(ctx.author.id)
                if data["wallet"] < bet_amount:
                    await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                    return
                
                # Slot machine logic
                symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]
                weights = [30, 25, 20, 15, 7, 2, 1]  # Rarity weights
                
                reel1 = random.choices(symbols, weights=weights)[0]
                reel2 = random.choices(symbols, weights=weights)[0]
                reel3 = random.choices(symbols, weights=weights)[0]
                
                # Calculate winnings
                if reel1 == reel2 == reel3:
                    if reel1 == "💎":
                        multiplier = 100  # Jackpot!
                    elif reel1 == "7️⃣":
                        multiplier = 50
                    elif reel1 == "🔔":
                        multiplier = 20
                    else:
                        multiplier = 10
                elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
                    multiplier = 2  # Two matching
                else:
                    multiplier = 0  # No match
                
                winnings = bet_amount * multiplier
                profit = winnings - bet_amount
                
                # Update data
                data["wallet"] -= bet_amount
                data["wallet"] += winnings
                
                gambling_stats = data.setdefault("gambling", {})
                gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
                
                if profit > 0:
                    gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
                else:
                    gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
                
                success = await update_user_data(ctx.author.id, data)
                if not success:
                    await ctx.send("❌ Failed to process slots game. Please try again later.")
                    return
            except ConnectionError:
                embed = discord.Embed(
                    title="⚠️ Connection Error",
                    description="Unable to connect to database. Please try again in a moment.",
                    color=discord.Color.orange()
                )
                await ctx.send(embed=embed)
                return
            except Exception as e:
                embed = discord.Embed(
                    title="❌ Slots Game Error",
                    description="An error occurred while playing slots. Please try again later.",
                    color=discord.Color.red()
                )
                embed.set_footer(text="If this problem persists, please contact support")
                await ctx.send(embed=embed)
                return
            
            # Create result embed
            if multiplier > 0:
                color = discord.Color.green() if multiplier >= 10 else discord.Color.gold()
                title = "🎉 WINNER!" if multiplier >= 10 else "✨ You Win!"
            else:
                color = discord.Color.red()
                title = "💸 Better Luck Next Time!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎰 Slot Result",
                value=f"```\n{reel1} | {reel2} | {reel3}\n```",
                inline=False
            )
            
            if multiplier > 0:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        except Exception as e:
            await ctx.send("❌ An error occurred while playing slots!")

    @bot.command(name="dice", aliases=["diceroll"])
    async def dice_command(ctx, bet: str = None, prediction: str = None):
        """Dice prediction game: bet on high (7+) or low (6-) with 2x payout (min bet $5). Supports k/m/b/t suffixes."""
        if not bet or not prediction:
            await ctx.send("❌ Usage: `!dice <bet> <high/low>`\nExample: `!dice 50 high` or `!dice 2k low`")
            return
        
        try:
            bet_amount = parse_amount(bet)
            pred = prediction.lower()
            
            if bet_amount < 5:
                await ctx.send("🎲 Minimum bet is $5!")
                return
            
            if pred not in ['high', 'low']:
                await ctx.send("❌ Prediction must be 'high' or 'low'!")
                return
            
            data = await get_user_data(ctx.author.id)
            if data["wallet"] < bet_amount:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            # Roll two dice
            dice1 = random.randint(1, 6)
            dice2 = random.randint(1, 6)
            total = dice1 + dice2
            
            # Determine win/loss
            if (pred == 'high' and total >= 7) or (pred == 'low' and total <= 6):
                winnings = bet_amount * 2
                profit = bet_amount
                won = True
            else:
                winnings = 0
                profit = -bet_amount
                won = False
            
            # Update data
            data["wallet"] -= bet_amount
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
            
            await update_user_data(ctx.author.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 You Win!" if won else "💸 You Lose!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎲 Dice Result",
                value=f"```\nDice 1: {dice1}\nDice 2: {dice2}\nTotal: {total}\n\nYour prediction: {pred.title()}\nActual: {'High' if total >= 7 else 'Low'}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid values! Use proper bet amount and high/low prediction.")
        except Exception as e:
            await ctx.send("❌ An error occurred while playing dice!")

    @bot.command(name="roulette", aliases=["roul"])
    async def roulette_command(ctx, bet: str = None, bet_type: str = None):
        """Classic roulette: bet on red/black/odd/even (2x) or specific numbers (36x). Min bet $10. Supports k/m/b/t suffixes."""
        if not bet or not bet_type:
            await ctx.send("❌ Usage: `!roulette <bet> <type>`\nTypes: red, black, odd, even, or number (0-36)\nExample: `!roulette 100 red` or `!roulette 50 17`")
            return
        
        try:
            bet_amount = parse_amount(bet)
            bet_type_val = bet_type.lower()
            
            if bet_amount < 10:
                await ctx.send("🎯 Minimum bet is $10!")
                return
            
            data = await get_user_data(ctx.author.id)
            if data["wallet"] < bet_amount:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            # Spin the wheel
            number = random.randint(0, 36)
            is_red = number in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
            is_black = number != 0 and not is_red
            is_odd = number % 2 == 1 if number != 0 else False
            is_even = number % 2 == 0 if number != 0 else False
            
            # Calculate winnings
            won = False
            multiplier = 0
            
            if bet_type_val.isdigit() and 0 <= int(bet_type_val) <= 36:
                if number == int(bet_type_val):
                    won = True
                    multiplier = 35  # Single number bet
            elif bet_type_val == 'red' and is_red:
                won = True
                multiplier = 1
            elif bet_type_val == 'black' and is_black:
                won = True
                multiplier = 1
            elif bet_type_val == 'odd' and is_odd:
                won = True
                multiplier = 1
            elif bet_type_val == 'even' and is_even:
                won = True
                multiplier = 1
            
            winnings = bet_amount * (multiplier + 1) if won else 0
            profit = winnings - bet_amount if won else -bet_amount
            
            # Update data
            data["wallet"] -= bet_amount
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
            
            await update_user_data(ctx.author.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 Winner!" if won else "💸 House Wins!"
            
            ball_color = "🔴" if is_red else "⚫" if is_black else "🟢"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎯 Roulette Result",
                value=f"```\nNumber: {number} {ball_color}\nColor: {'Red' if is_red else 'Black' if is_black else 'Green'}\nParity: {'Odd' if is_odd else 'Even' if is_even else 'Zero'}\n\nYour bet: {bet_type_val.title()}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier + 1}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid values! Use proper bet amount and bet type.")
        except Exception as e:
            await ctx.send("❌ An error occurred while playing roulette!")

    @bot.command(name="rps", aliases=["rockpaperscissors"])
    async def rps_command(ctx, bet: str = None, choice: str = None):
        """Rock Paper Scissors game with 2x payout for wins, tie refunds bet (min bet $5). Supports k/m/b/t suffixes."""
        if not bet or not choice:
            await ctx.send("❌ Usage: `!rps <bet> <choice>`\nExample: `!rps 100 rock` or `!rps 5k scissors`\nChoices: rock, paper, scissors")
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 5:
                await ctx.send("✂️ Minimum bet is $5!")
                return
            
            data = await get_user_data(ctx.author.id)
            if data["wallet"] < bet_amount:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            # Validate choice
            player_choice = choice.lower().strip()
            valid_choices = ['rock', 'paper', 'scissors']
            if player_choice not in valid_choices:
                await ctx.send("❌ Invalid choice! Please choose: rock, paper, or scissors")
                return
            
            # Create RPS game instance
            rps_game = RPSGame(ctx.author.id, bet_amount, player_choice)
            result = rps_game.play()
            
            # Update user data
            data["wallet"] -= bet_amount
            data["wallet"] += result["payout"]
            
            # Update gambling statistics
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            # Update RPS-specific stats
            gambling_stats["rps_games"] = gambling_stats.get("rps_games", 0) + 1
            if result["result"] == "win":
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + (result["payout"] - bet_amount)
                gambling_stats["rps_wins"] = gambling_stats.get("rps_wins", 0) + 1
            elif result["result"] == "lose":
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
                gambling_stats["rps_losses"] = gambling_stats.get("rps_losses", 0) + 1
            else:  # tie
                gambling_stats["rps_ties"] = gambling_stats.get("rps_ties", 0) + 1
            
            await update_user_data(ctx.author.id, data)
            
            # Create result embed
            embed = rps_game.get_result_embed()
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        except Exception as e:
            await ctx.send("❌ An error occurred while playing RPS!")

    @bot.command(name="gambling_stats", aliases=["gamblestats", "casinostats"])
    async def gambling_stats_command(ctx):
        """Display comprehensive gambling statistics including games played, total wins/losses, and game-specific performance metrics."""
        data = await get_user_data(ctx.author.id)
        gambling_stats = data.get("gambling", {})
        
        embed = discord.Embed(
            title="🎰 Your Gambling Statistics",
            description="Complete overview of your casino performance",
            color=discord.Color.gold()
        )
        
        games_played = gambling_stats.get('games_played', 0)
        total_won = gambling_stats.get('total_won', 0)
        total_lost = gambling_stats.get('total_lost', 0)
        net_profit = total_won - total_lost
        
        embed.add_field(
            name="🎯 Performance Overview",
            value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net P&L: ${abs(net_profit):,.2f}\n+ Total Won: ${total_won:,.2f}\n- Total Lost: ${total_lost:,.2f}\nGames Played: {games_played}```",
            inline=False
        )
        
        if games_played > 0:
            win_rate = (total_won / (total_won + total_lost) * 100) if (total_won + total_lost) > 0 else 0
            avg_bet = (total_won + total_lost) / games_played if games_played > 0 else 0
            
            embed.add_field(
                name="📊 Statistics",
                value=f"**Win Rate:** {win_rate:.1f}%\n**Average Bet:** ${avg_bet:,.2f}\n**Biggest Win:** ${gambling_stats.get('biggest_win', 0):,.2f}",
                inline=True
            )
            
            # Add RPS-specific statistics if available
            rps_games = gambling_stats.get('rps_games', 0)
            if rps_games > 0:
                rps_wins = gambling_stats.get('rps_wins', 0)
                rps_losses = gambling_stats.get('rps_losses', 0)
                rps_ties = gambling_stats.get('rps_ties', 0)
                rps_win_rate = (rps_wins / rps_games * 100) if rps_games > 0 else 0
                
                embed.add_field(
                    name="✂️ Rock Paper Scissors Stats",
                    value=f"**Games:** {rps_games}\n**Wins:** {rps_wins} ({rps_win_rate:.1f}%)\n**Losses:** {rps_losses}\n**Ties:** {rps_ties}",
                    inline=True
                )
        
        embed.set_footer(text="Remember to gamble responsibly!")
        await ctx.send(embed=embed)

    # Slash command versions for RPS
    @bot.tree.command(name="rps", description="Play Rock Paper Scissors")
    @app_commands.describe(bet="Amount to bet", choice="Your choice: rock, paper, or scissors")
    @app_commands.choices(choice=[
        app_commands.Choice(name="Rock", value="rock"),
        app_commands.Choice(name="Paper", value="paper"),
        app_commands.Choice(name="Scissors", value="scissors")
    ])
    async def rps_slash(interaction: discord.Interaction, bet: str, choice: str):
        """Play Rock Paper Scissors via slash command"""
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 5:
                await interaction.response.send_message("✂️ Minimum bet is $5!", ephemeral=True)
                return
            
            data = await get_user_data(interaction.user.id)
            if data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Create RPS game instance
            rps_game = RPSGame(interaction.user.id, bet_amount, choice)
            result = rps_game.play()
            
            # Update user data
            data["wallet"] -= bet_amount
            data["wallet"] += result["payout"]
            
            # Update gambling statistics
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            # Update RPS-specific stats
            gambling_stats["rps_games"] = gambling_stats.get("rps_games", 0) + 1
            if result["result"] == "win":
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + (result["payout"] - bet_amount)
                gambling_stats["rps_wins"] = gambling_stats.get("rps_wins", 0) + 1
            elif result["result"] == "lose":
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
                gambling_stats["rps_losses"] = gambling_stats.get("rps_losses", 0) + 1
            else:  # tie
                gambling_stats["rps_ties"] = gambling_stats.get("rps_ties", 0) + 1
            
            await update_user_data(interaction.user.id, data)
            
            # Create result embed
            embed = rps_game.get_result_embed()
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        except ConnectionError:
            if not interaction.response.is_done():
                await interaction.response.send_message("⚠️ Connection error. Please try again in a moment.", ephemeral=True)
        except Exception as e:
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ An error occurred while playing RPS! Please try again later.", ephemeral=True)

    # Enhanced RPS-1 System
    class EnhancedRPSGame:
        """Enhanced Rock Paper Scissors game including PvP, betting, difficulty modes"""
        
        def __init__(self, player_id: int, bet_amount: float, player_choice: str, difficulty: str = "easy"):
            self.player_id = player_id
            self.bet_amount = bet_amount
            self.player_choice = player_choice.lower()
            self.difficulty = difficulty.lower()
            self.computer_choice = None
            self.result = None
            self.payout = 0
            
            # Choice emojis for display
            self.choice_emojis = {
                'rock': '🪨',
                'paper': '📄', 
                'scissors': '✂️'
            }
        
        def get_computer_choice(self) -> str:
            """Determine computer choice based on difficulty"""
            choices = ['rock', 'paper', 'scissors']
            
            if self.difficulty == 'easy':
                # Completely random (50/50 odds for player)
                return random.choice(choices)
            elif self.difficulty == 'medium':
                # Bot slightly favors winning (60/40 odds against player)
                winning_choice = {
                    'rock': 'paper',
                    'paper': 'scissors', 
                    'scissors': 'rock'
                }[self.player_choice]
                return random.choices([winning_choice] + [c for c in choices if c != winning_choice], 
                                    weights=[0.6, 0.2, 0.2])[0]
            elif self.difficulty == 'hard':
                # Bot heavily favors winning (70/30 odds against player)
                winning_choice = {
                    'rock': 'paper',
                    'paper': 'scissors',
                    'scissors': 'rock'
                }[self.player_choice]
                return random.choices([winning_choice] + [c for c in choices if c != winning_choice],
                                    weights=[0.7, 0.15, 0.15])[0]
            else:
                return random.choice(choices)
        
        def play(self) -> dict:
            """Play the RPS game and return result"""
            self.computer_choice = self.get_computer_choice()
            
            # Determine winner
            if self.player_choice == self.computer_choice:
                self.result = "tie"
                self.payout = self.bet_amount  # Refund bet
            elif (
                (self.player_choice == "rock" and self.computer_choice == "scissors") or
                (self.player_choice == "paper" and self.computer_choice == "rock") or
                (self.player_choice == "scissors" and self.computer_choice == "paper")
            ):
                self.result = "win"
                # Different multipliers based on difficulty
                multipliers = {'easy': 1.5, 'medium': 2.0, 'hard': 3.0}
                self.payout = self.bet_amount * multipliers.get(self.difficulty, 2.0)
            else:
                self.result = "lose"
                self.payout = 0  # Lose everything
            
            return {
                "player_choice": self.player_choice,
                "computer_choice": self.computer_choice,
                "result": self.result,
                "bet_amount": self.bet_amount,
                "payout": self.payout,
                "difficulty": self.difficulty,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        
        def get_result_embed(self) -> discord.Embed:
            """Create Discord embed for game results"""
            if self.result == "win":
                color = discord.Color.green()
                title = "🎉 You Win!"
            elif self.result == "tie":
                color = discord.Color.gold()
                title = "🤝 It's a Tie!"
            else:
                color = discord.Color.red()
                title = "💸 You Lose!"
            
            embed = discord.Embed(title=title, color=color)
            
            # Show choices with emojis
            player_emoji = self.choice_emojis.get(self.player_choice, self.player_choice)
            computer_emoji = self.choice_emojis.get(self.computer_choice, self.computer_choice)
            
            embed.add_field(
                name="✂️ Game Result",
                value=(
                    f"**You:** {player_emoji} {self.player_choice.title()}\n"
                    f"**Computer:** {computer_emoji} {self.computer_choice.title()}\n"
                    f"**Difficulty:** {self.difficulty.title()}"
                ),
                inline=False
            )
            
            # Show payout information
            if self.result == "win":
                profit = self.payout - self.bet_amount
                multiplier = self.payout / self.bet_amount
                embed.add_field(
                    name="💰 Winnings",
                    value=(
                        f"**Bet:** ${self.bet_amount:,.2f}\n"
                        f"**Multiplier:** {multiplier:.1f}x\n"
                        f"**Won:** ${self.payout:,.2f}\n"
                        f"**Profit:** +${profit:,.2f}"
                    ),
                    inline=True
                )
            elif self.result == "tie":
                embed.add_field(
                    name="🤝 Refund",
                    value=f"**Bet:** ${self.bet_amount:,.2f}\n**Refunded:** ${self.payout:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${self.bet_amount:,.2f}\n**Lost:** ${self.bet_amount:,.2f}",
                    inline=True
                )
            
            return embed
    
    # PvP Challenge System
    class RPSChallenge:
        """Handles PvP RPS challenges between users"""
        
        def __init__(self, challenger_id: int, challenged_id: int, bet_amount: float):
            self.challenger_id = challenger_id
            self.challenged_id = challenged_id
            self.bet_amount = bet_amount
            self.challenger_choice = None
            self.challenged_choice = None
            self.accepted = False
            self.completed = False
            self.winner_id = None
            self.created_at = datetime.now(timezone.utc)
        
        def is_expired(self) -> bool:
            """Check if challenge has expired (2 minutes timeout)"""
            return datetime.now(timezone.utc) - self.created_at > timedelta(minutes=2)
        
        def resolve_game(self) -> dict:
            """Resolve the PvP game once both choices are made"""
            if not self.challenger_choice or not self.challenged_choice:
                return None
            
            # Determine winner
            if self.challenger_choice == self.challenged_choice:
                result = "tie"
                self.winner_id = None
            elif (
                (self.challenger_choice == "rock" and self.challenged_choice == "scissors") or
                (self.challenger_choice == "paper" and self.challenged_choice == "rock") or
                (self.challenger_choice == "scissors" and self.challenged_choice == "paper")
            ):
                result = "challenger_wins"
                self.winner_id = self.challenger_id
            else:
                result = "challenged_wins"
                self.winner_id = self.challenged_id
            
            self.completed = True
            return {
                "result": result,
                "winner_id": self.winner_id,
                "challenger_choice": self.challenger_choice,
                "challenged_choice": self.challenged_choice,
                "bet_amount": self.bet_amount
            }
    
    # Global storage for active challenges
    active_challenges = {}
    user_cooldowns = {}
    
    class RPSChallengeView(ui.View):
        """Interactive view for RPS challenge acceptance"""
        
        def __init__(self, challenge: RPSChallenge, timeout: float = 120.0):
            super().__init__(timeout=timeout)
            self.challenge = challenge
        
        @ui.button(label='Accept Challenge', style=discord.ButtonStyle.green, emoji='✅')
        async def accept_challenge(self, interaction: discord.Interaction, button: ui.Button):
            if interaction.user.id != self.challenge.challenged_id:
                await interaction.response.send_message("This challenge is not for you!", ephemeral=True)
                return
            
            # Check if challenged user has enough funds
            data = await get_user_data(self.challenge.challenged_id)
            if data["wallet"] < self.challenge.bet_amount:
                await interaction.response.send_message(
                    f"💸 You don't have enough funds! You need ${self.challenge.bet_amount:,.2f} but only have ${data['wallet']:,.2f}",
                    ephemeral=True
                )
                return
            
            self.challenge.accepted = True
            
            # Deduct bets from both players
            challenger_data = await get_user_data(self.challenge.challenger_id)
            challenged_data = await get_user_data(self.challenge.challenged_id)
            
            challenger_data["wallet"] -= self.challenge.bet_amount
            challenged_data["wallet"] -= self.challenge.bet_amount
            
            await update_user_data(self.challenge.challenger_id, challenger_data)
            await update_user_data(self.challenge.challenged_id, challenged_data)
            
            # Create choice selection view
            choice_view = RPSChoiceView(self.challenge)
            
            embed = discord.Embed(
                title="🎮 Challenge Accepted!",
                description="Both players must now make their choices!",
                color=discord.Color.green()
            )
            embed.add_field(
                name="💰 Pot",
                value=f"${self.challenge.bet_amount * 2:,.2f} (Winner takes all)",
                inline=True
            )
            
            await interaction.response.edit_message(embed=embed, view=choice_view)
        
        @ui.button(label='Decline', style=discord.ButtonStyle.red, emoji='❌')
        async def decline_challenge(self, interaction: discord.Interaction, button: ui.Button):
            if interaction.user.id != self.challenge.challenged_id:
                await interaction.response.send_message("This challenge is not for you!", ephemeral=True)
                return
            
            # Refund challenger
            challenger_data = await get_user_data(self.challenge.challenger_id)
            challenger_data["wallet"] += self.challenge.bet_amount
            await update_user_data(self.challenge.challenger_id, challenger_data)
            
            # Remove from active challenges
            if interaction.message.id in active_challenges:
                del active_challenges[interaction.message.id]
            
            embed = discord.Embed(
                title="❌ Challenge Declined",
                description="The challenge has been declined. Bet has been refunded.",
                color=discord.Color.red()
            )
            
            await interaction.response.edit_message(embed=embed, view=None)
        
        async def on_timeout(self):
            """Handle timeout - refund challenger"""
            challenger_data = await get_user_data(self.challenge.challenger_id)
            challenger_data["wallet"] += self.challenge.bet_amount
            await update_user_data(self.challenge.challenger_id, challenger_data)
    
    class RPSChoiceView(ui.View):
        """Interactive view for making RPS choices in PvP"""
        
        def __init__(self, challenge: RPSChallenge, timeout: float = 120.0):
            super().__init__(timeout=timeout)
            self.challenge = challenge
        
        @ui.button(label='Rock', style=discord.ButtonStyle.secondary, emoji='🪨')
        async def choose_rock(self, interaction: discord.Interaction, button: ui.Button):
            await self.make_choice(interaction, 'rock')
        
        @ui.button(label='Paper', style=discord.ButtonStyle.secondary, emoji='📄')
        async def choose_paper(self, interaction: discord.Interaction, button: ui.Button):
            await self.make_choice(interaction, 'paper')
        
        @ui.button(label='Scissors', style=discord.ButtonStyle.secondary, emoji='✂️')
        async def choose_scissors(self, interaction: discord.Interaction, button: ui.Button):
            await self.make_choice(interaction, 'scissors')
        
        async def make_choice(self, interaction: discord.Interaction, choice: str):
            user_id = interaction.user.id
            
            if user_id == self.challenge.challenger_id:
                if self.challenge.challenger_choice:
                    await interaction.response.send_message("You've already made your choice!", ephemeral=True)
                    return
                self.challenge.challenger_choice = choice
                await interaction.response.send_message(f"You chose {choice.title()}! Waiting for opponent...", ephemeral=True)
            elif user_id == self.challenge.challenged_id:
                if self.challenge.challenged_choice:
                    await interaction.response.send_message("You've already made your choice!", ephemeral=True)
                    return
                self.challenge.challenged_choice = choice
                await interaction.response.send_message(f"You chose {choice.title()}! Waiting for opponent...", ephemeral=True)
            else:
                await interaction.response.send_message("You're not part of this challenge!", ephemeral=True)
                return
            
            # Check if both players have made choices
            if self.challenge.challenger_choice and self.challenge.challenged_choice:
                await self.resolve_challenge(interaction)
        
        async def resolve_challenge(self, interaction: discord.Interaction):
            """Resolve the PvP challenge"""
            result = self.challenge.resolve_game()
            
            # Get player names
            challenger = await bot.fetch_user(self.challenge.challenger_id)
            challenged = await bot.fetch_user(self.challenge.challenged_id)
            
            # Create result embed
            choice_emojis = {'rock': '🪨', 'paper': '📄', 'scissors': '✂️'}
            
            if result["result"] == "tie":
                # Refund both players
                challenger_data = await get_user_data(self.challenge.challenger_id)
                challenged_data = await get_user_data(self.challenge.challenged_id)
                
                challenger_data["wallet"] += self.challenge.bet_amount
                challenged_data["wallet"] += self.challenge.bet_amount
                
                await update_user_data(self.challenge.challenger_id, challenger_data)
                await update_user_data(self.challenge.challenged_id, challenged_data)
                
                embed = discord.Embed(
                    title="🤝 It's a Tie!",
                    description="Both players have been refunded their bets.",
                    color=discord.Color.gold()
                )
            else:
                # Award winner
                winner_id = result["winner_id"]
                winner_data = await get_user_data(winner_id)
                winner_data["wallet"] += self.challenge.bet_amount * 2  # Winner takes the pot
                await update_user_data(winner_id, winner_data)
                
                winner = challenger if winner_id == self.challenge.challenger_id else challenged
                loser = challenged if winner_id == self.challenge.challenger_id else challenger
                
                embed = discord.Embed(
                    title=f"🎉 {winner.display_name} Wins!",
                    description=f"Winner takes ${self.challenge.bet_amount * 2:,.2f}!",
                    color=discord.Color.green()
                )
                
                # Update PvP stats
                winner_data = await get_user_data(winner_id)
                loser_data = await get_user_data(loser.id)
                
                winner_stats = winner_data.setdefault("rps_pvp", {})
                loser_stats = loser_data.setdefault("rps_pvp", {})
                
                winner_stats["wins"] = winner_stats.get("wins", 0) + 1
                winner_stats["total_won"] = winner_stats.get("total_won", 0) + self.challenge.bet_amount
                
                loser_stats["losses"] = loser_stats.get("losses", 0) + 1
                loser_stats["total_lost"] = loser_stats.get("total_lost", 0) + self.challenge.bet_amount
                
                await update_user_data(winner_id, winner_data)
                await update_user_data(loser.id, loser_data)
            
            # Show choices
            challenger_emoji = choice_emojis.get(result["challenger_choice"], result["challenger_choice"])
            challenged_emoji = choice_emojis.get(result["challenged_choice"], result["challenged_choice"])
            
            embed.add_field(
                name="⚔️ Battle Results",
                value=(
                    f"**{challenger.display_name}:** {challenger_emoji} {result['challenger_choice'].title()}\n"
                    f"**{challenged.display_name}:** {challenged_emoji} {result['challenged_choice'].title()}"
                ),
                inline=False
            )
            
            # Remove from active challenges
            if interaction.message.id in active_challenges:
                del active_challenges[interaction.message.id]
            
            try:
                await interaction.edit_original_response(embed=embed, view=None)
            except:
                await interaction.followup.send(embed=embed)
    
    # Enhanced RPS-1 Command with Difficulty Selection
    @bot.command(name="rps1", aliases=["rps-1"])
    async def rps1_command(ctx, bet: str = None, choice: str = None, difficulty: str = "easy"):
        """Play enhanced Rock Paper Scissors with difficulty modes and better rewards"""
        if not bet or not choice:
            embed = discord.Embed(
                title="✂️ Enhanced Rock Paper Scissors (RPS-1)",
                description="Play RPS with difficulty modes and better rewards!",
                color=discord.Color.blue()
            )
            embed.add_field(
                name="📋 Usage",
                value="`!rps1 <bet> <choice> [difficulty]`",
                inline=False
            )
            embed.add_field(
                name="🎯 Choices",
                value="rock, paper, scissors",
                inline=True
            )
            embed.add_field(
                name="🎮 Difficulty Modes",
                value="**Easy:** 1.5x payout (50% win rate)\n**Medium:** 2x payout (40% win rate)\n**Hard:** 3x payout (30% win rate)",
                inline=True
            )
            embed.add_field(
                name="💡 Examples",
                value="`!rps1 100 rock`\n`!rps1 5k scissors hard`\n`!rps1 2.5m paper medium`",
                inline=False
            )
            await ctx.send(embed=embed)
            return
        
        # Check cooldown
        now = datetime.now(timezone.utc)
        cooldown_key = f"rps1_{ctx.author.id}"
        if cooldown_key in user_cooldowns:
            last_play = user_cooldowns[cooldown_key]
            if now - last_play < timedelta(seconds=10):
                remaining = 10 - (now - last_play).seconds
                await ctx.send(f"⏰ You're on cooldown! Wait {remaining} seconds.")
                return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 5:
                await ctx.send("✂️ Minimum bet is $5!")
                return
            
            data = await get_user_data(ctx.author.id)
            if data["wallet"] < bet_amount:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            # Validate choice
            player_choice = choice.lower().strip()
            valid_choices = ['rock', 'paper', 'scissors']
            if player_choice not in valid_choices:
                await ctx.send("❌ Invalid choice! Please choose: rock, paper, or scissors")
                return
            
            # Validate difficulty
            valid_difficulties = ['easy', 'medium', 'hard']
            if difficulty.lower() not in valid_difficulties:
                await ctx.send("❌ Invalid difficulty! Choose from: easy, medium, hard")
                return
            
            # Set cooldown
            user_cooldowns[cooldown_key] = now
            
            # Create Enhanced RPS game instance
            rps_game = EnhancedRPSGame(ctx.author.id, bet_amount, player_choice, difficulty)
            result = rps_game.play()
            
            # Update user data
            data["wallet"] -= bet_amount
            data["wallet"] += result["payout"]
            
            # Update gambling statistics
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            # Update RPS1-specific stats
            rps1_stats = data.setdefault("rps1_stats", {})
            rps1_stats["games_played"] = rps1_stats.get("games_played", 0) + 1
            rps1_stats[difficulty + "_games"] = rps1_stats.get(difficulty + "_games", 0) + 1
            
            if result["result"] == "win":
                profit = result["payout"] - bet_amount
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
                rps1_stats["wins"] = rps1_stats.get("wins", 0) + 1
                rps1_stats["total_won"] = rps1_stats.get("total_won", 0) + profit
            elif result["result"] == "lose":
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
                rps1_stats["losses"] = rps1_stats.get("losses", 0) + 1
                rps1_stats["total_lost"] = rps1_stats.get("total_lost", 0) + bet_amount
            else:  # tie
                rps1_stats["ties"] = rps1_stats.get("ties", 0) + 1
            
            await update_user_data(ctx.author.id, data)
            
            # Create result embed
            embed = rps_game.get_result_embed()
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f} | 10s cooldown active")
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        except Exception as e:
            await ctx.send("❌ An error occurred while playing RPS-1!")
    
    # PvP Challenge Command
    @bot.command(name="rps_challenge", aliases=["rpsc"])
    async def rps_challenge_command(ctx, user: discord.Member = None, bet: str = None):
        """Challenge another user to Rock Paper Scissors PvP"""
        if not user or not bet:
            embed = discord.Embed(
                title="⚔️ RPS PvP Challenge",
                description="Challenge other users to Rock Paper Scissors battles!",
                color=discord.Color.purple()
            )
            embed.add_field(
                name="📋 Usage",
                value="`!rps_challenge @user <bet>`",
                inline=False
            )
            embed.add_field(
                name="💡 Example",
                value="`!rps_challenge @friend 1000`",
                inline=False
            )
            embed.add_field(
                name="⚡ Rules",
                value="• Both players must have enough funds\n• Winner takes the entire pot\n• 2 minute timeout for acceptance\n• Ties result in refunds",
                inline=False
            )
            await ctx.send(embed=embed)
            return
        
        if user.bot:
            await ctx.send("❌ You can't challenge bots!")
            return
        
        if user.id == ctx.author.id:
            await ctx.send("❌ You can't challenge yourself!")
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 10:
                await ctx.send("⚔️ Minimum bet for PvP is $10!")
                return
            
            # Check challenger funds
            challenger_data = await get_user_data(ctx.author.id)
            if challenger_data["wallet"] < bet_amount:
                await ctx.send(f"💸 You don't have enough funds! You need ${bet_amount:,.2f} but only have ${challenger_data['wallet']:,.2f}")
                return
            
            # Check challenged user funds
            challenged_data = await get_user_data(user.id)
            if challenged_data["wallet"] < bet_amount:
                await ctx.send(f"💸 {user.display_name} doesn't have enough funds for this bet! They need ${bet_amount:,.2f} but only have ${challenged_data['wallet']:,.2f}")
                return
            
            # Deduct bet from challenger (will be refunded if declined/timeout)
            challenger_data["wallet"] -= bet_amount
            await update_user_data(ctx.author.id, challenger_data)
            
            # Create challenge
            challenge = RPSChallenge(ctx.author.id, user.id, bet_amount)
            
            # Create challenge embed
            embed = discord.Embed(
                title="⚔️ RPS Challenge!",
                description=f"{ctx.author.display_name} challenges {user.display_name} to Rock Paper Scissors!",
                color=discord.Color.purple()
            )
            embed.add_field(
                name="💰 Bet Amount",
                value=f"${bet_amount:,.2f} each",
                inline=True
            )
            embed.add_field(
                name="🏆 Total Pot",
                value=f"${bet_amount * 2:,.2f}",
                inline=True
            )
            embed.add_field(
                name="⏰ Timeout",
                value="2 minutes",
                inline=True
            )
            embed.set_footer(text="Challenger's bet has been deducted and will be refunded if declined.")
            
            # Create view
            view = RPSChallengeView(challenge)
            message = await ctx.send(f"{user.mention}", embed=embed, view=view)
            
            # Store challenge
            active_challenges[message.id] = challenge
            
        except ValueError:
            await ctx.send("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        except Exception as e:
            await ctx.send("❌ An error occurred while creating the challenge!")
    
    # RPS Stats Command
    @bot.command(name="rps_stats", aliases=["rpsstats"])
    async def rps_stats_command(ctx, user: discord.Member = None):
        """View RPS statistics for yourself or another user"""
        target_user = user or ctx.author
        data = await get_user_data(target_user.id)
        
        # Regular RPS stats
        gambling_stats = data.get("gambling", {})
        rps_games = gambling_stats.get("rps_games", 0)
        rps_wins = gambling_stats.get("rps_wins", 0)
        rps_losses = gambling_stats.get("rps_losses", 0)
        rps_ties = gambling_stats.get("rps_ties", 0)
        
        # Enhanced RPS-1 stats
        rps1_stats = data.get("rps1_stats", {})
        rps1_games = rps1_stats.get("games_played", 0)
        rps1_wins = rps1_stats.get("wins", 0)
        rps1_losses = rps1_stats.get("losses", 0)
        rps1_ties = rps1_stats.get("ties", 0)
        rps1_won = rps1_stats.get("total_won", 0)
        rps1_lost = rps1_stats.get("total_lost", 0)
        
        # PvP stats
        pvp_stats = data.get("rps_pvp", {})
        pvp_wins = pvp_stats.get("wins", 0)
        pvp_losses = pvp_stats.get("losses", 0)
        pvp_won = pvp_stats.get("total_won", 0)
        pvp_lost = pvp_stats.get("total_lost", 0)
        
        embed = discord.Embed(
            title=f"✂️ RPS Statistics - {target_user.display_name}",
            color=discord.Color.blue()
        )
        
        if rps_games > 0:
            rps_win_rate = (rps_wins / rps_games * 100) if rps_games > 0 else 0
            embed.add_field(
                name="🎮 Classic RPS",
                value=(
                    f"**Games:** {rps_games}\n"
                    f"**Wins:** {rps_wins} ({rps_win_rate:.1f}%)\n"
                    f"**Losses:** {rps_losses}\n"
                    f"**Ties:** {rps_ties}"
                ),
                inline=True
            )
        
        if rps1_games > 0:
            rps1_win_rate = (rps1_wins / rps1_games * 100) if rps1_games > 0 else 0
            rps1_net = rps1_won - rps1_lost
            embed.add_field(
                name="🎯 Enhanced RPS-1",
                value=(
                    f"**Games:** {rps1_games}\n"
                    f"**Wins:** {rps1_wins} ({rps1_win_rate:.1f}%)\n"
                    f"**Losses:** {rps1_losses}\n"
                    f"**Ties:** {rps1_ties}\n"
                    f"**Net P&L:** ${rps1_net:+,.2f}"
                ),
                inline=True
            )
            
            # Difficulty breakdown
            easy_games = rps1_stats.get("easy_games", 0)
            medium_games = rps1_stats.get("medium_games", 0)
            hard_games = rps1_stats.get("hard_games", 0)
            
            if easy_games + medium_games + hard_games > 0:
                embed.add_field(
                    name="📊 Difficulty Breakdown",
                    value=(
                        f"**Easy:** {easy_games} games\n"
                        f"**Medium:** {medium_games} games\n"
                        f"**Hard:** {hard_games} games"
                    ),
                    inline=True
                )
        
        if pvp_wins + pvp_losses > 0:
            pvp_total_games = pvp_wins + pvp_losses
            pvp_win_rate = (pvp_wins / pvp_total_games * 100) if pvp_total_games > 0 else 0
            pvp_net = pvp_won - pvp_lost
            embed.add_field(
                name="⚔️ PvP Battles",
                value=(
                    f"**Games:** {pvp_total_games}\n"
                    f"**Wins:** {pvp_wins} ({pvp_win_rate:.1f}%)\n"
                    f"**Losses:** {pvp_losses}\n"
                    f"**Net P&L:** ${pvp_net:+,.2f}"
                ),
                inline=True
            )
        
        if rps_games == 0 and rps1_games == 0 and pvp_wins + pvp_losses == 0:
            embed.description = "No RPS games played yet! Try `!rps`, `!rps1`, or `!rps_challenge`"
        
        await ctx.send(embed=embed)
    
    # Slash command versions
    @bot.tree.command(name="rps1", description="Play enhanced Rock Paper Scissors with difficulty modes")
    @app_commands.describe(
        bet="Amount to bet",
        choice="Your choice: rock, paper, or scissors",
        difficulty="Difficulty level: easy (1.5x), medium (2x), hard (3x)"
    )
    @app_commands.choices(
        choice=[
            app_commands.Choice(name="Rock", value="rock"),
            app_commands.Choice(name="Paper", value="paper"),
            app_commands.Choice(name="Scissors", value="scissors")
        ],
        difficulty=[
            app_commands.Choice(name="Easy (1.5x payout)", value="easy"),
            app_commands.Choice(name="Medium (2x payout)", value="medium"), 
            app_commands.Choice(name="Hard (3x payout)", value="hard")
        ]
    )
    async def rps1_slash(interaction: discord.Interaction, bet: str, choice: str, difficulty: str = "easy"):
        """Play enhanced Rock Paper Scissors via slash command"""
        # Check cooldown
        now = datetime.now(timezone.utc)
        cooldown_key = f"rps1_{interaction.user.id}"
        if cooldown_key in user_cooldowns:
            last_play = user_cooldowns[cooldown_key]
            if now - last_play < timedelta(seconds=10):
                remaining = 10 - (now - last_play).seconds
                await interaction.response.send_message(f"⏰ You're on cooldown! Wait {remaining} seconds.", ephemeral=True)
                return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 5:
                await interaction.response.send_message("✂️ Minimum bet is $5!", ephemeral=True)
                return
            
            data = await get_user_data(interaction.user.id)
            if data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Set cooldown
            user_cooldowns[cooldown_key] = now
            
            # Create Enhanced RPS game instance
            rps_game = EnhancedRPSGame(interaction.user.id, bet_amount, choice, difficulty)
            result = rps_game.play()
            
            # Update user data
            data["wallet"] -= bet_amount
            data["wallet"] += result["payout"]
            
            # Update gambling statistics
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            # Update RPS1-specific stats
            rps1_stats = data.setdefault("rps1_stats", {})
            rps1_stats["games_played"] = rps1_stats.get("games_played", 0) + 1
            rps1_stats[difficulty + "_games"] = rps1_stats.get(difficulty + "_games", 0) + 1
            
            if result["result"] == "win":
                profit = result["payout"] - bet_amount
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
                rps1_stats["wins"] = rps1_stats.get("wins", 0) + 1
                rps1_stats["total_won"] = rps1_stats.get("total_won", 0) + profit
            elif result["result"] == "lose":
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
                rps1_stats["losses"] = rps1_stats.get("losses", 0) + 1
                rps1_stats["total_lost"] = rps1_stats.get("total_lost", 0) + bet_amount
            else:  # tie
                rps1_stats["ties"] = rps1_stats.get("ties", 0) + 1
            
            await update_user_data(interaction.user.id, data)
            
            # Create result embed
            embed = rps_game.get_result_embed()
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f} | 10s cooldown active")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while playing RPS-1!", ephemeral=True)
    
    @bot.tree.command(name="rps_challenge", description="Challenge another user to Rock Paper Scissors PvP")
    @app_commands.describe(user="User to challenge", bet="Amount each player bets")
    async def rps_challenge_slash(interaction: discord.Interaction, user: discord.Member, bet: str):
        """Challenge another user to RPS PvP via slash command"""
        if user.bot:
            await interaction.response.send_message("❌ You can't challenge bots!", ephemeral=True)
            return
        
        if user.id == interaction.user.id:
            await interaction.response.send_message("❌ You can't challenge yourself!", ephemeral=True)
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 10:
                await interaction.response.send_message("⚔️ Minimum bet for PvP is $10!", ephemeral=True)
                return
            
            # Check challenger funds
            challenger_data = await get_user_data(interaction.user.id)
            if challenger_data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 You don't have enough funds! You need ${bet_amount:,.2f} but only have ${challenger_data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Check challenged user funds
            challenged_data = await get_user_data(user.id)
            if challenged_data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 {user.display_name} doesn't have enough funds for this bet! They need ${bet_amount:,.2f} but only have ${challenged_data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Deduct bet from challenger
            challenger_data["wallet"] -= bet_amount
            await update_user_data(interaction.user.id, challenger_data)
            
            # Create challenge
            challenge = RPSChallenge(interaction.user.id, user.id, bet_amount)
            
            # Create challenge embed
            embed = discord.Embed(
                title="⚔️ RPS Challenge!",
                description=f"{interaction.user.display_name} challenges {user.display_name} to Rock Paper Scissors!",
                color=discord.Color.purple()
            )
            embed.add_field(
                name="💰 Bet Amount",
                value=f"${bet_amount:,.2f} each",
                inline=True
            )
            embed.add_field(
                name="🏆 Total Pot",
                value=f"${bet_amount * 2:,.2f}",
                inline=True
            )
            embed.add_field(
                name="⏰ Timeout",
                value="2 minutes",
                inline=True
            )
            embed.set_footer(text="Challenger's bet has been deducted and will be refunded if declined.")
            
            # Create view
            view = RPSChallengeView(challenge)
            
            await interaction.response.send_message(f"{user.mention}", embed=embed, view=view)
            
            # Store challenge
            message = await interaction.original_response()
            active_challenges[message.id] = challenge
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while creating the challenge!", ephemeral=True)
    
    @bot.tree.command(name="rps_stats", description="View RPS statistics for yourself or another user")
    @app_commands.describe(user="User to view stats for (optional)")
    async def rps_stats_slash(interaction: discord.Interaction, user: discord.Member = None):
        """View RPS statistics via slash command"""
        target_user = user or interaction.user
        data = await get_user_data(target_user.id)
        
        # Regular RPS stats
        gambling_stats = data.get("gambling", {})
        rps_games = gambling_stats.get("rps_games", 0)
        rps_wins = gambling_stats.get("rps_wins", 0)
        rps_losses = gambling_stats.get("rps_losses", 0)
        rps_ties = gambling_stats.get("rps_ties", 0)
        
        # Enhanced RPS-1 stats
        rps1_stats = data.get("rps1_stats", {})
        rps1_games = rps1_stats.get("games_played", 0)
        rps1_wins = rps1_stats.get("wins", 0)
        rps1_losses = rps1_stats.get("losses", 0)
        rps1_ties = rps1_stats.get("ties", 0)
        rps1_won = rps1_stats.get("total_won", 0)
        rps1_lost = rps1_stats.get("total_lost", 0)
        
        # PvP stats
        pvp_stats = data.get("rps_pvp", {})
        pvp_wins = pvp_stats.get("wins", 0)
        pvp_losses = pvp_stats.get("losses", 0)
        pvp_won = pvp_stats.get("total_won", 0)
        pvp_lost = pvp_stats.get("total_lost", 0)
        
        embed = discord.Embed(
            title=f"✂️ RPS Statistics - {target_user.display_name}",
            color=discord.Color.blue()
        )
        
        if rps_games > 0:
            rps_win_rate = (rps_wins / rps_games * 100) if rps_games > 0 else 0
            embed.add_field(
                name="🎮 Classic RPS",
                value=(
                    f"**Games:** {rps_games}\n"
                    f"**Wins:** {rps_wins} ({rps_win_rate:.1f}%)\n"
                    f"**Losses:** {rps_losses}\n"
                    f"**Ties:** {rps_ties}"
                ),
                inline=True
            )
        
        if rps1_games > 0:
            rps1_win_rate = (rps1_wins / rps1_games * 100) if rps1_games > 0 else 0
            rps1_net = rps1_won - rps1_lost
            embed.add_field(
                name="🎯 Enhanced RPS-1",
                value=(
                    f"**Games:** {rps1_games}\n"
                    f"**Wins:** {rps1_wins} ({rps1_win_rate:.1f}%)\n"
                    f"**Losses:** {rps1_losses}\n"
                    f"**Ties:** {rps1_ties}\n"
                    f"**Net P&L:** ${rps1_net:+,.2f}"
                ),
                inline=True
            )
            
            # Difficulty breakdown
            easy_games = rps1_stats.get("easy_games", 0)
            medium_games = rps1_stats.get("medium_games", 0)
            hard_games = rps1_stats.get("hard_games", 0)
            
            if easy_games + medium_games + hard_games > 0:
                embed.add_field(
                    name="📊 Difficulty Breakdown",
                    value=(
                        f"**Easy:** {easy_games} games\n"
                        f"**Medium:** {medium_games} games\n"
                        f"**Hard:** {hard_games} games"
                    ),
                    inline=True
                )
        
        if pvp_wins + pvp_losses > 0:
            pvp_total_games = pvp_wins + pvp_losses
            pvp_win_rate = (pvp_wins / pvp_total_games * 100) if pvp_total_games > 0 else 0
            pvp_net = pvp_won - pvp_lost
            embed.add_field(
                name="⚔️ PvP Battles",
                value=(
                    f"**Games:** {pvp_total_games}\n"
                    f"**Wins:** {pvp_wins} ({pvp_win_rate:.1f}%)\n"
                    f"**Losses:** {pvp_losses}\n"
                    f"**Net P&L:** ${pvp_net:+,.2f}"
                ),
                inline=True
            )
        
        if rps_games == 0 and rps1_games == 0 and pvp_wins + pvp_losses == 0:
            embed.description = "No RPS games played yet! Try `/rps`, `/rps1`, or `/rps_challenge`"
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    # Slash command versions for gaming commands
    @bot.tree.command(name="casino", description="Access the elite casino and gaming lounge")
    async def casino_slash(interaction: discord.Interaction):
        """Access the elite casino and gaming lounge"""
        data = await get_user_data(interaction.user.id)
        gambling_stats = data.get("gambling", {})
        
        embed = discord.Embed(
            title="🎰 Elite Casino & Gaming Lounge",
            description="Test your luck and win big! 🍀",
            color=discord.Color.red()
        )
        
        embed.add_field(
            name="🎯 Your Stats",
            value=f"```yaml\nGames Played: {gambling_stats.get('games_played', 0)}\nTotal Won: ${gambling_stats.get('total_won', 0):,.2f}\nTotal Lost: ${gambling_stats.get('total_lost', 0):,.2f}\nNet P&L: ${gambling_stats.get('total_won', 0) - gambling_stats.get('total_lost', 0):,.2f}```",
            inline=False
        )
        
        embed.add_field(
            name="🎲 Available Games",
            value=(
                "🎰 `/slots <bet>` - Classic slot machine\n"
                "🎲 `/dice <bet> <high/low>` - Dice prediction game\n"
                "🎯 `/roulette <bet> <type>` - Roulette wheel\n"
                "✂️ `/rps <bet> <choice>` - Rock Paper Scissors\n"
                "🃏 `/blackjack <bet>` - Coming soon!\n"
                "🐎 `/horserace <bet>` - Coming soon!"
            ),
            inline=False
        )
        
        embed.set_footer(text="Gamble responsibly! Set limits and know when to stop.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @bot.tree.command(name="slots", description="Play the slot machine")
    @app_commands.describe(bet="Amount to bet (supports k/m/b/t suffixes)")
    async def slots_slash(interaction: discord.Interaction, bet: str):
        """Play the slot machine"""
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 10:
                await interaction.response.send_message("🎰 Minimum bet is $10!", ephemeral=True)
                return
            
            data = await get_user_data(interaction.user.id)
            if data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Slot machine logic
            symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]
            weights = [30, 25, 20, 15, 7, 2, 1]  # Rarity weights
            
            reel1 = random.choices(symbols, weights=weights)[0]
            reel2 = random.choices(symbols, weights=weights)[0]
            reel3 = random.choices(symbols, weights=weights)[0]
            
            # Calculate winnings
            if reel1 == reel2 == reel3:
                if reel1 == "💎":
                    multiplier = 100  # Jackpot!
                elif reel1 == "7️⃣":
                    multiplier = 50
                elif reel1 == "🔔":
                    multiplier = 20
                else:
                    multiplier = 10
            elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
                multiplier = 2  # Two matching
            else:
                multiplier = 0  # No match
            
            winnings = bet_amount * multiplier
            profit = winnings - bet_amount
            
            # Update data
            data["wallet"] -= bet_amount
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if profit > 0:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
            
            await update_user_data(interaction.user.id, data)
            
            # Create result embed
            if multiplier > 0:
                color = discord.Color.green() if multiplier >= 10 else discord.Color.gold()
                title = "🎉 WINNER!" if multiplier >= 10 else "✨ You Win!"
            else:
                color = discord.Color.red()
                title = "💸 Better Luck Next Time!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎰 Slot Result",
                value=f"```\n{reel1} | {reel2} | {reel3}\n```",
                inline=False
            )
            
            if multiplier > 0:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
    
    @bot.tree.command(name="dice", description="Play the dice roll game")
    @app_commands.describe(bet="Amount to bet (supports k/m/b/t suffixes)", prediction="Predict high (7-12) or low (2-6)")
    @app_commands.choices(prediction=[
        app_commands.Choice(name="High (7-12)", value="high"),
        app_commands.Choice(name="Low (2-6)", value="low")
    ])
    async def dice_slash(interaction: discord.Interaction, bet: str, prediction: str):
        """Play the dice roll game"""
        try:
            bet_amount = parse_amount(bet)
            pred = prediction.lower()
            
            if bet_amount < 5:
                await interaction.response.send_message("🎲 Minimum bet is $5!", ephemeral=True)
                return
            
            data = await get_user_data(interaction.user.id)
            if data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Roll two dice
            dice1 = random.randint(1, 6)
            dice2 = random.randint(1, 6)
            total = dice1 + dice2
            
            # Determine win/loss
            if (pred == 'high' and total >= 7) or (pred == 'low' and total <= 6):
                winnings = bet_amount * 2
                profit = bet_amount
                won = True
            else:
                winnings = 0
                profit = -bet_amount
                won = False
            
            # Update data
            data["wallet"] -= bet_amount
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
            
            await update_user_data(interaction.user.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 You Win!" if won else "💸 You Lose!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎲 Dice Result",
                value=f"```\nDice 1: {dice1}\nDice 2: {dice2}\nTotal: {total}\n\nYour prediction: {pred.title()}\nActual: {'High' if total >= 7 else 'Low'}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid values! Use proper bet amount and high/low prediction.", ephemeral=True)
    
    @bot.tree.command(name="roulette", description="Play roulette")
    @app_commands.describe(bet="Amount to bet (supports k/m/b/t suffixes)", bet_type="Type of bet (red, black, odd, even, or number 0-36)")
    async def roulette_slash(interaction: discord.Interaction, bet: str, bet_type: str):
        """Play roulette"""
        try:
            bet_amount = parse_amount(bet)
            bet_type_val = bet_type.lower()
            
            if bet_amount < 10:
                await interaction.response.send_message("🎯 Minimum bet is $10!", ephemeral=True)
                return
            
            data = await get_user_data(interaction.user.id)
            if data["wallet"] < bet_amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Spin the wheel
            number = random.randint(0, 36)
            is_red = number in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
            is_black = number != 0 and not is_red
            is_odd = number % 2 == 1 if number != 0 else False
            is_even = number % 2 == 0 if number != 0 else False
            
            # Calculate winnings
            won = False
            multiplier = 0
            
            if bet_type_val.isdigit() and 0 <= int(bet_type_val) <= 36:
                if number == int(bet_type_val):
                    won = True
                    multiplier = 35  # Single number bet
            elif bet_type_val == 'red' and is_red:
                won = True
                multiplier = 1
            elif bet_type_val == 'black' and is_black:
                won = True
                multiplier = 1
            elif bet_type_val == 'odd' and is_odd:
                won = True
                multiplier = 1
            elif bet_type_val == 'even' and is_even:
                won = True
                multiplier = 1
            
            winnings = bet_amount * (multiplier + 1) if won else 0
            profit = winnings - bet_amount if won else -bet_amount
            
            # Update data
            data["wallet"] -= bet_amount
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
            
            await update_user_data(interaction.user.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 Winner!" if won else "💸 House Wins!"
            
            ball_color = "🔴" if is_red else "⚫" if is_black else "🟢"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎯 Roulette Result",
                value=f"```\nNumber: {number} {ball_color}\nColor: {'Red' if is_red else 'Black' if is_black else 'Green'}\nParity: {'Odd' if is_odd else 'Even' if is_even else 'Zero'}\n\nYour bet: {bet_type_val.title()}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier + 1}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid values! Use proper bet amount and bet type.", ephemeral=True)
    
    @bot.tree.command(name="gambling_stats", description="View your gambling statistics")
    async def gambling_stats_slash(interaction: discord.Interaction):
        """View your gambling statistics"""
        data = await get_user_data(interaction.user.id)
        gambling_stats = data.get("gambling", {})
        
        embed = discord.Embed(
            title="🎰 Your Gambling Statistics",
            description="Complete overview of your casino performance",
            color=discord.Color.gold()
        )
        
        games_played = gambling_stats.get('games_played', 0)
        total_won = gambling_stats.get('total_won', 0)
        total_lost = gambling_stats.get('total_lost', 0)
        net_profit = total_won - total_lost
        
        embed.add_field(
            name="🎯 Performance Overview",
            value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net P&L: ${abs(net_profit):,.2f}\n+ Total Won: ${total_won:,.2f}\n- Total Lost: ${total_lost:,.2f}\nGames Played: {games_played}```",
            inline=False
        )
        
        if games_played > 0:
            win_rate = (total_won / (total_won + total_lost) * 100) if (total_won + total_lost) > 0 else 0
            avg_bet = (total_won + total_lost) / games_played if games_played > 0 else 0
            
            embed.add_field(
                name="📊 Statistics",
                value=f"**Win Rate:** {win_rate:.1f}%\n**Average Bet:** ${avg_bet:,.2f}\n**Biggest Win:** ${gambling_stats.get('biggest_win', 0):,.2f}",
                inline=True
            )
            
            # Add RPS-specific statistics if available
            rps_games = gambling_stats.get('rps_games', 0)
            if rps_games > 0:
                rps_wins = gambling_stats.get('rps_wins', 0)
                rps_losses = gambling_stats.get('rps_losses', 0)
                rps_ties = gambling_stats.get('rps_ties', 0)
                rps_win_rate = (rps_wins / rps_games * 100) if rps_games > 0 else 0
                
                embed.add_field(
                    name="✂️ Rock Paper Scissors Stats",
                    value=f"**Games:** {rps_games}\n**Wins:** {rps_wins} ({rps_win_rate:.1f}%)\n**Losses:** {rps_losses}\n**Ties:** {rps_ties}",
                    inline=True
                )
        
        embed.set_footer(text="Remember to gamble responsibly!")
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    print("✅ Gaming commands module loaded successfully")
