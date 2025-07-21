"""
Gaming commands module for GetAlife Bot
Contains casino, slots, dice, roulette, RPS commands and gambling statistics
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timezone
import random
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
    
    @bot.command(name="casino", aliases=["gambling", "games"])
    async def casino_command(ctx):
        """Access the elite casino and gaming lounge"""
        data = get_user_data(ctx.author.id)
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

    @bot.command(name="slots", aliases=["slot"])
    async def slots_command(ctx, bet: str = None):
        """Play the slot machine"""
        if not bet:
            await ctx.send("❌ Usage: `!slots <bet>`\nExample: `!slots 100` or `!slots 5k`")
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 10:
                await ctx.send("🎰 Minimum bet is $10!")
                return
            
            data = get_user_data(ctx.author.id)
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
            
            update_user_data(ctx.author.id, data)
            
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
        """Play the dice roll game"""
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
            
            data = get_user_data(ctx.author.id)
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
            
            update_user_data(ctx.author.id, data)
            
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
        """Play roulette"""
        if not bet or not bet_type:
            await ctx.send("❌ Usage: `!roulette <bet> <type>`\nTypes: red, black, odd, even, or number (0-36)\nExample: `!roulette 100 red` or `!roulette 50 17`")
            return
        
        try:
            bet_amount = parse_amount(bet)
            bet_type_val = bet_type.lower()
            
            if bet_amount < 10:
                await ctx.send("🎯 Minimum bet is $10!")
                return
            
            data = get_user_data(ctx.author.id)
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
            
            update_user_data(ctx.author.id, data)
            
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
        """Play Rock Paper Scissors"""
        if not bet or not choice:
            await ctx.send("❌ Usage: `!rps <bet> <choice>`\nExample: `!rps 100 rock` or `!rps 5k scissors`\nChoices: rock, paper, scissors")
            return
        
        try:
            bet_amount = parse_amount(bet)
            if bet_amount < 5:
                await ctx.send("✂️ Minimum bet is $5!")
                return
            
            data = get_user_data(ctx.author.id)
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
            
            update_user_data(ctx.author.id, data)
            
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
        """View your gambling statistics"""
        data = get_user_data(ctx.author.id)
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
            
            data = get_user_data(interaction.user.id)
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
            
            update_user_data(interaction.user.id, data)
            
            # Create result embed
            embed = rps_game.get_result_embed()
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while playing RPS!", ephemeral=True)

    print("✅ Gaming commands module loaded successfully")