"""
Enhanced Gaming System for GetAlife Bot
Includes blackjack, lottery, daily challenges, and more casino games
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
import random
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
import json
import os

# Helper function for parsing amounts
def parse_amount_helper(amount_str):
    """
    Parse amount string with k, m, b, t suffixes.
    Examples: "5k" -> 5000, "2.5m" -> 2500000, "1b" -> 1000000000
    """
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
    
    amount_str = str(amount_str).lower().strip()
    
    if not amount_str:
        raise ValueError("Amount cannot be empty")
    
    amount_str = amount_str.replace(',', '')
    
    multipliers = {
        'k': 1_000,
        'm': 1_000_000, 
        'b': 1_000_000_000,
        't': 1_000_000_000_000
    }
    
    if len(amount_str) > 1 and amount_str[-1] in multipliers:
        suffix = amount_str[-1]
        number_part = amount_str[:-1]
        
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
        try:
            result = float(amount_str)
            if result < 0:
                raise ValueError("Amount cannot be negative")
            return result
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")

class BlackjackGame:
    """Complete Blackjack implementation with Discord UI"""
    
    def __init__(self, player_id: int, bet_amount: float):
        self.player_id = player_id
        self.bet_amount = bet_amount
        self.deck = self.create_deck()
        self.player_hand = []
        self.dealer_hand = []
        self.game_over = False
        self.player_busted = False
        self.dealer_busted = False
        self.doubled_down = False
        
    def create_deck(self) -> List[Dict]:
        """Create a standard 52-card deck"""
        suits = ['♠️', '♥️', '♦️', '♣️']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        deck = []
        for suit in suits:
            for rank in ranks:
                value = 11 if rank == 'A' else 10 if rank in ['J', 'Q', 'K'] else int(rank)
                deck.append({'rank': rank, 'suit': suit, 'value': value})
        random.shuffle(deck)
        return deck
    
    def deal_card(self) -> Dict:
        """Deal a card from the deck"""
        return self.deck.pop()
    
    def calculate_hand_value(self, hand: List[Dict]) -> int:
        """Calculate the value of a hand, handling Aces properly"""
        value = 0
        aces = 0
        
        for card in hand:
            if card['rank'] == 'A':
                aces += 1
                value += 11
            else:
                value += card['value']
        
        # Adjust for Aces
        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        
        return value
    
    def format_hand(self, hand: List[Dict], hide_first=False) -> str:
        """Format hand for display"""
        if hide_first and len(hand) > 1:
            cards = ['🎴'] + [f"{card['rank']}{card['suit']}" for card in hand[1:]]
        else:
            cards = [f"{card['rank']}{card['suit']}" for card in hand]
        return ' '.join(cards)
    
    def start_game(self):
        """Start the blackjack game"""
        # Deal initial cards
        self.player_hand.append(self.deal_card())
        self.dealer_hand.append(self.deal_card())
        self.player_hand.append(self.deal_card())
        self.dealer_hand.append(self.deal_card())
        
        # Check for blackjack
        if self.calculate_hand_value(self.player_hand) == 21:
            self.game_over = True
    
    def hit(self):
        """Player hits"""
        if not self.game_over:
            self.player_hand.append(self.deal_card())
            if self.calculate_hand_value(self.player_hand) > 21:
                self.player_busted = True
                self.game_over = True
    
    def stand(self):
        """Player stands, dealer plays"""
        while self.calculate_hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self.deal_card())
        
        if self.calculate_hand_value(self.dealer_hand) > 21:
            self.dealer_busted = True
        
        self.game_over = True
    
    def double_down(self):
        """Player doubles down"""
        if len(self.player_hand) == 2 and not self.doubled_down:
            self.doubled_down = True
            self.bet_amount *= 2
            self.hit()
            if not self.player_busted:
                self.stand()
            return True
        return False
    
    def get_result(self) -> Dict:
        """Get game result and payout"""
        if not self.game_over:
            return {'winner': None, 'payout': 0, 'reason': 'Game in progress'}
        
        player_value = self.calculate_hand_value(self.player_hand)
        dealer_value = self.calculate_hand_value(self.dealer_hand)
        
        if self.player_busted:
            return {'winner': 'dealer', 'payout': 0, 'reason': 'Player busted'}
        elif self.dealer_busted:
            return {'winner': 'player', 'payout': self.bet_amount * 2, 'reason': 'Dealer busted'}
        elif player_value == 21 and len(self.player_hand) == 2:
            if dealer_value == 21 and len(self.dealer_hand) == 2:
                return {'winner': 'tie', 'payout': self.bet_amount, 'reason': 'Both blackjack'}
            else:
                return {'winner': 'player', 'payout': self.bet_amount * 2.5, 'reason': 'Blackjack!'}
        elif dealer_value == 21 and len(self.dealer_hand) == 2:
            return {'winner': 'dealer', 'payout': 0, 'reason': 'Dealer blackjack'}
        elif player_value > dealer_value:
            return {'winner': 'player', 'payout': self.bet_amount * 2, 'reason': f'Player {player_value} vs Dealer {dealer_value}'}
        elif dealer_value > player_value:
            return {'winner': 'dealer', 'payout': 0, 'reason': f'Dealer {dealer_value} vs Player {player_value}'}
        else:
            return {'winner': 'tie', 'payout': self.bet_amount, 'reason': 'Push'}

class BlackjackView(ui.View):
    """Discord UI for Blackjack game"""
    
    def __init__(self, game: BlackjackGame, get_user_data_func, update_user_data_func):
        super().__init__(timeout=300)
        self.game = game
        self.get_user_data = get_user_data_func
        self.update_user_data = update_user_data_func
        
        # Disable double down if not available
        if len(self.game.player_hand) != 2 or self.game.doubled_down:
            self.double_down_button.disabled = True
    
    @ui.button(label='Hit', style=discord.ButtonStyle.primary, emoji='🎯')
    async def hit_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.game.player_id:
            await interaction.response.send_message("This is not your game!", ephemeral=True)
            return
        
        self.game.hit()
        
        if self.game.game_over:
            await self.end_game(interaction)
        else:
            embed = self.create_game_embed()
            # Disable double down after first hit
            self.double_down_button.disabled = True
            await interaction.response.edit_message(embed=embed, view=self)
    
    @ui.button(label='Stand', style=discord.ButtonStyle.secondary, emoji='✋')
    async def stand_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.game.player_id:
            await interaction.response.send_message("This is not your game!", ephemeral=True)
            return
        
        self.game.stand()
        await self.end_game(interaction)
    
    @ui.button(label='Double Down', style=discord.ButtonStyle.success, emoji='⚡')
    async def double_down_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.game.player_id:
            await interaction.response.send_message("This is not your game!", ephemeral=True)
            return
        
        # Check if player has enough money to double
        data = self.get_user_data(self.game.player_id)
        if data['wallet'] < self.game.bet_amount:
            await interaction.response.send_message("❌ Insufficient funds to double down!", ephemeral=True)
            return
        
        if self.game.double_down():
            await self.end_game(interaction)
        else:
            await interaction.response.send_message("❌ Cannot double down at this point!", ephemeral=True)
    
    async def end_game(self, interaction: discord.Interaction):
        """End the game and process results"""
        result = self.game.get_result()
        
        # Update user data
        data = self.get_user_data(self.game.player_id)
        data['wallet'] += result['payout'] - self.game.bet_amount
        
        # Update gambling stats
        gambling_stats = data.setdefault('gambling', {})
        gambling_stats['games_played'] = gambling_stats.get('games_played', 0) + 1
        
        if result['winner'] == 'player':
            profit = result['payout'] - self.game.bet_amount
            gambling_stats['total_won'] = gambling_stats.get('total_won', 0) + profit
        elif result['winner'] == 'dealer':
            gambling_stats['total_lost'] = gambling_stats.get('total_lost', 0) + self.game.bet_amount
        
        self.update_user_data(self.game.player_id, data)
        
        # Create final embed
        embed = self.create_final_embed(result)
        
        # Disable all buttons
        for item in self.children:
            item.disabled = True
        
        await interaction.response.edit_message(embed=embed, view=self)
    
    def create_game_embed(self) -> discord.Embed:
        """Create embed for ongoing game"""
        player_value = self.game.calculate_hand_value(self.game.player_hand)
        dealer_value = self.game.calculate_hand_value(self.game.dealer_hand)
        
        embed = discord.Embed(
            title="🃏 Blackjack Game",
            description=f"Bet: ${self.game.bet_amount:,.2f}",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name=f"🎯 Your Hand ({player_value})",
            value=self.game.format_hand(self.game.player_hand),
            inline=False
        )
        
        embed.add_field(
            name="🏠 Dealer Hand (?)",
            value=self.game.format_hand(self.game.dealer_hand, hide_first=True),
            inline=False
        )
        
        if player_value == 21 and len(self.game.player_hand) == 2:
            embed.add_field(name="🎉", value="BLACKJACK!", inline=False)
        elif player_value > 21:
            embed.add_field(name="💥", value="BUSTED!", inline=False)
        
        return embed
    
    def create_final_embed(self, result: Dict) -> discord.Embed:
        """Create embed for game end"""
        player_value = self.game.calculate_hand_value(self.game.player_hand)
        dealer_value = self.game.calculate_hand_value(self.game.dealer_hand)
        
        if result['winner'] == 'player':
            color = discord.Color.green()
            title = "🎉 You Win!"
        elif result['winner'] == 'dealer':
            color = discord.Color.red()
            title = "💸 Dealer Wins!"
        else:
            color = discord.Color.gold()
            title = "🤝 Push (Tie)"
        
        embed = discord.Embed(
            title=title,
            description=result['reason'],
            color=color
        )
        
        embed.add_field(
            name=f"🎯 Your Hand ({player_value})",
            value=self.game.format_hand(self.game.player_hand),
            inline=True
        )
        
        embed.add_field(
            name=f"🏠 Dealer Hand ({dealer_value})",
            value=self.game.format_hand(self.game.dealer_hand),
            inline=True
        )
        
        embed.add_field(
            name="💰 Result",
            value=f"**Bet:** ${self.game.bet_amount:,.2f}\n**Payout:** ${result['payout']:,.2f}\n**Profit:** ${result['payout'] - self.game.bet_amount:+,.2f}",
            inline=False
        )
        
        return embed

class LotterySystem:
    """Daily lottery system"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.lottery_file = os.path.join('data', 'lottery.json')
        self.ensure_lottery_file()
    
    def ensure_lottery_file(self):
        """Ensure lottery data file exists"""
        os.makedirs('data', exist_ok=True)
        if not os.path.exists(self.lottery_file):
            with open(self.lottery_file, 'w') as f:
                json.dump({
                    'current_pot': 0,
                    'entries': [],
                    'last_draw': None,
                    'winner_history': []
                }, f)
    
    def load_lottery_data(self) -> Dict:
        """Load lottery data from file"""
        try:
            with open(self.lottery_file, 'r') as f:
                return json.load(f)
        except:
            return {
                'current_pot': 0,
                'entries': [],
                'last_draw': None,
                'winner_history': []
            }
    
    def save_lottery_data(self, data: Dict):
        """Save lottery data to file"""
        with open(self.lottery_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    async def buy_ticket(self, user_id: int, amount: float, get_user_data_func, update_user_data_func) -> bool:
        """Buy lottery ticket"""
        # Check minimum amount
        if amount < 100:
            return False, "Minimum lottery ticket price is $100"
        
        # Check user funds
        user_data = get_user_data_func(user_id)
        if user_data['wallet'] < amount:
            return False, f"Insufficient funds. You have ${user_data['wallet']:,.2f}"
        
        # Process purchase
        user_data['wallet'] -= amount
        update_user_data_func(user_id, user_data)
        
        # Add to lottery
        lottery_data = self.load_lottery_data()
        lottery_data['current_pot'] += amount
        lottery_data['entries'].append({
            'user_id': user_id,
            'amount': amount,
            'timestamp': datetime.now(timezone.utc).isoformat()
        })
        self.save_lottery_data(lottery_data)
        
        return True, f"Lottery ticket purchased! ${amount:,.2f} added to pot."
    
    async def draw_winner(self, get_user_data_func, update_user_data_func):
        """Draw lottery winner"""
        lottery_data = self.load_lottery_data()
        
        if not lottery_data['entries']:
            return None, "No entries in current lottery"
        
        # Calculate total tickets (weighted by amount)
        total_weight = sum(entry['amount'] for entry in lottery_data['entries'])
        
        # Select winner based on weight
        random_value = random.uniform(0, total_weight)
        current_weight = 0
        winner = None
        
        for entry in lottery_data['entries']:
            current_weight += entry['amount']
            if random_value <= current_weight:
                winner = entry
                break
        
        if not winner:
            winner = lottery_data['entries'][-1]  # Fallback
        
        # Process winnings
        pot = lottery_data['current_pot']
        winner_data = get_user_data_func(winner['user_id'])
        winner_data['wallet'] += pot
        update_user_data_func(winner['user_id'], winner_data)
        
        # Update lottery data
        lottery_data['winner_history'].append({
            'user_id': winner['user_id'],
            'amount_won': pot,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'entries': len(lottery_data['entries'])
        })
        
        # Keep only last 10 winners
        if len(lottery_data['winner_history']) > 10:
            lottery_data['winner_history'] = lottery_data['winner_history'][-10:]
        
        # Reset lottery
        lottery_data['current_pot'] = 0
        lottery_data['entries'] = []
        lottery_data['last_draw'] = datetime.now(timezone.utc).isoformat()
        
        self.save_lottery_data(lottery_data)
        
        return winner, pot

class DailyChallengeSystem:
    """Daily challenge system with rotating goals"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.challenge_file = os.path.join('data', 'challenges.json')
        self.ensure_challenge_file()
        
        # Define challenge types
        self.challenge_types = [
            {
                'type': 'invest_red',
                'title': '📉 Contrarian Investor',
                'description': 'Invest in a stock that is down today',
                'reward_coins': 500,
                'reward_gems': 10,
                'check_func': self.check_invest_red
            },
            {
                'type': 'play_games',
                'title': '🎰 Casino Regular',
                'description': 'Play 3 casino games',
                'reward_coins': 300,
                'reward_gems': 5,
                'check_func': self.check_play_games
            },
            {
                'type': 'earn_return',
                'title': '📈 Profit Master',
                'description': 'Achieve 5% return on any investment',
                'reward_coins': 1000,
                'reward_gems': 25,
                'check_func': self.check_earn_return
            },
            {
                'type': 'social_trade',
                'title': '🤝 Social Trader',
                'description': 'Make a trade in the same stock as another user',
                'reward_coins': 750,
                'reward_gems': 15,
                'check_func': self.check_social_trade
            },
            {
                'type': 'diversify',
                'title': '🎯 Diversification Expert',
                'description': 'Own stocks in 3 different sectors',
                'reward_coins': 800,
                'reward_gems': 20,
                'check_func': self.check_diversify
            }
        ]
    
    def ensure_challenge_file(self):
        """Ensure challenge data file exists"""
        os.makedirs('data', exist_ok=True)
        if not os.path.exists(self.challenge_file):
            with open(self.challenge_file, 'w') as f:
                json.dump({
                    'current_challenge': None,
                    'challenge_date': None,
                    'completed_users': []
                }, f)
    
    def load_challenge_data(self) -> Dict:
        """Load challenge data"""
        try:
            with open(self.challenge_file, 'r') as f:
                return json.load(f)
        except:
            return {
                'current_challenge': None,
                'challenge_date': None,
                'completed_users': []
            }
    
    def save_challenge_data(self, data: Dict):
        """Save challenge data"""
        with open(self.challenge_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_daily_challenge(self) -> Dict:
        """Get current daily challenge"""
        challenge_data = self.load_challenge_data()
        today = datetime.utcnow().date().isoformat()
        
        # Check if we need a new challenge
        if challenge_data['challenge_date'] != today:
            # Reset for new day
            challenge_data['challenge_date'] = today
            challenge_data['completed_users'] = []
            challenge_data['current_challenge'] = random.choice(self.challenge_types)
            self.save_challenge_data(challenge_data)
        
        return challenge_data
    
    async def check_completion(self, user_id: int, action_type: str, action_data: Dict, get_user_data_func, update_user_data_func):
        """Check if user completed today's challenge"""
        challenge_data = self.get_daily_challenge()
        
        if not challenge_data['current_challenge']:
            return False
        
        # Check if user already completed today's challenge
        if str(user_id) in challenge_data['completed_users']:
            return False
        
        challenge = challenge_data['current_challenge']
        
        # Check completion based on challenge type
        if challenge['check_func'](action_type, action_data):
            # Award rewards
            user_data = get_user_data_func(user_id)
            user_data['wallet'] += challenge['reward_coins']
            
            # Add gems to user data
            user_data.setdefault('gems', 0)
            user_data['gems'] += challenge['reward_gems']
            
            update_user_data_func(user_id, user_data)
            
            # Mark as completed
            challenge_data['completed_users'].append(str(user_id))
            self.save_challenge_data(challenge_data)
            
            return True, challenge
        
        return False, None
    
    def check_invest_red(self, action_type: str, action_data: Dict) -> bool:
        """Check if user invested in a red stock"""
        if action_type == 'invest' and action_data.get('price_change', 0) < 0:
            return True
        return False
    
    def check_play_games(self, action_type: str, action_data: Dict) -> bool:
        """Check if user played 3 games"""
        if action_type == 'game_played':
            return action_data.get('games_today', 0) >= 3
        return False
    
    def check_earn_return(self, action_type: str, action_data: Dict) -> bool:
        """Check if user earned 5% return"""
        if action_type == 'trade_profit' and action_data.get('return_percent', 0) >= 5:
            return True
        return False
    
    def check_social_trade(self, action_type: str, action_data: Dict) -> bool:
        """Check if user made social trade"""
        if action_type == 'social_trade':
            return True
        return False
    
    def check_diversify(self, action_type: str, action_data: Dict) -> bool:
        """Check if user owns stocks in 3+ sectors"""
        if action_type == 'portfolio_check':
            return action_data.get('unique_sectors', 0) >= 3
        return False

def setup_enhanced_games(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup enhanced gaming commands"""
    
    # Initialize systems
    lottery_system = LotterySystem(bot, db_ref)
    challenge_system = DailyChallengeSystem(bot, db_ref)
    
    @bot.tree.command(name="blackjack", description="Play blackjack against the dealer")
    @app_commands.describe(amount="Amount to bet (minimum $50)")
    async def blackjack(interaction: discord.Interaction, amount: float):
        """Start a blackjack game"""
        try:
            if amount < 50:
                await interaction.response.send_message("🃏 Minimum bet for blackjack is $50!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Deduct bet amount
            data['wallet'] -= amount
            update_user_data_func(interaction.user.id, data)
            
            # Create and start game
            game = BlackjackGame(interaction.user.id, amount)
            game.start_game()
            
            # Create view and embed
            view = BlackjackView(game, get_user_data_func, update_user_data_func)
            embed = view.create_game_embed()
            
            await interaction.response.send_message(embed=embed, view=view)
            
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while starting blackjack!", ephemeral=True)
    
    @bot.tree.command(name="lottery", description="Buy lottery tickets or check current pot")
    @app_commands.describe(action="Action: 'buy' or 'status'", amount="Amount to spend on tickets (for buy action)")
    async def lottery(interaction: discord.Interaction, action: str, amount: Optional[float] = None):
        """Lottery system commands"""
        try:
            action = action.lower()
            
            if action == "buy":
                if amount is None:
                    await interaction.response.send_message("❌ Please specify amount to spend on lottery tickets!", ephemeral=True)
                    return
                
                success, message = await lottery_system.buy_ticket(
                    interaction.user.id, amount, get_user_data_func, update_user_data_func
                )
                
                if success:
                    lottery_data = lottery_system.load_lottery_data()
                    embed = discord.Embed(
                        title="🎟️ Lottery Ticket Purchased!",
                        description=message,
                        color=discord.Color.green()
                    )
                    embed.add_field(
                        name="💰 Current Pot",
                        value=f"${lottery_data['current_pot']:,.2f}",
                        inline=True
                    )
                    embed.add_field(
                        name="🎫 Total Entries",
                        value=f"{len(lottery_data['entries'])} tickets",
                        inline=True
                    )
                    await interaction.response.send_message(embed=embed)
                else:
                    await interaction.response.send_message(f"❌ {message}", ephemeral=True)
            
            elif action == "status":
                lottery_data = lottery_system.load_lottery_data()
                embed = discord.Embed(
                    title="🎰 Daily Lottery Status",
                    description="Winner drawn every 24 hours!",
                    color=discord.Color.gold()
                )
                
                embed.add_field(
                    name="💰 Current Pot",
                    value=f"${lottery_data['current_pot']:,.2f}",
                    inline=True
                )
                embed.add_field(
                    name="🎫 Total Entries",
                    value=f"{len(lottery_data['entries'])} tickets",
                    inline=True
                )
                
                if lottery_data['winner_history']:
                    last_winner = lottery_data['winner_history'][-1]
                    try:
                        user = await interaction.client.fetch_user(last_winner['user_id'])
                        embed.add_field(
                            name="🏆 Last Winner",
                            value=f"{user.display_name}\n${last_winner['amount_won']:,.2f}",
                            inline=True
                        )
                    except:
                        embed.add_field(
                            name="🏆 Last Winner",
                            value=f"${last_winner['amount_won']:,.2f}",
                            inline=True
                        )
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("❌ Action must be 'buy' or 'status'!", ephemeral=True)
                
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred with the lottery system!", ephemeral=True)
    
    @bot.tree.command(name="daily_challenge", description="View today's challenge and your progress")
    async def daily_challenge(interaction: discord.Interaction):
        """Show today's daily challenge"""
        try:
            challenge_data = challenge_system.get_daily_challenge()
            
            if not challenge_data['current_challenge']:
                await interaction.response.send_message("❌ No challenge available today!", ephemeral=True)
                return
            
            challenge = challenge_data['current_challenge']
            completed = str(interaction.user.id) in challenge_data['completed_users']
            
            embed = discord.Embed(
                title="🎯 Daily Challenge",
                description=challenge['title'],
                color=discord.Color.green() if completed else discord.Color.blue()
            )
            
            embed.add_field(
                name="📋 Challenge",
                value=challenge['description'],
                inline=False
            )
            
            embed.add_field(
                name="🏆 Rewards",
                value=f"💰 ${challenge['reward_coins']:,}\n💎 {challenge['reward_gems']} gems",
                inline=True
            )
            
            embed.add_field(
                name="✅ Status",
                value="Completed! ✨" if completed else "In Progress...",
                inline=True
            )
            
            embed.add_field(
                name="📊 Completion",
                value=f"{len(challenge_data['completed_users'])} users completed",
                inline=True
            )
            
            embed.set_footer(text="Challenge resets daily at midnight UTC")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while loading the challenge!", ephemeral=True)
    
    # Prefix command versions
    @bot.command(name="blackjack")
    async def blackjack_prefix(ctx, amount: str = None):
        """Prefix version of blackjack"""
        if not amount:
            await ctx.send("❌ Usage: `!blackjack <amount>`\nExample: `!blackjack 100`")
            return
        
        try:
            # Parse amount with k/m/b/t support
            bet_amount = parse_amount_helper(amount)
            
            if bet_amount < 50:
                await ctx.send("🃏 Minimum bet for blackjack is $50!")
                return
            
            data = get_user_data_func(ctx.author.id)
            if data['wallet'] < bet_amount:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            # Deduct bet
            data['wallet'] -= bet_amount
            update_user_data_func(ctx.author.id, data)
            
            # Create game
            game = BlackjackGame(ctx.author.id, bet_amount)
            game.start_game()
            
            view = BlackjackView(game, get_user_data_func, update_user_data_func)
            embed = view.create_game_embed()
            
            await ctx.send(embed=embed, view=view)
            
        except ValueError:
            await ctx.send("❌ Invalid amount! Use numbers or k/m/b/t suffixes.")
        except Exception as e:
            await ctx.send("❌ An error occurred while starting blackjack!")
    
    @bot.command(name="lottery")
    async def lottery_prefix(ctx, action: str = None, amount: str = None):
        """Prefix version of lottery"""
        if not action:
            await ctx.send("❌ Usage: `!lottery <buy/status> [amount]`\nExamples: `!lottery buy 500`, `!lottery status`")
            return
        
        action = action.lower()
        
        try:
            if action == "buy":
                if not amount:
                    await ctx.send("❌ Please specify amount: `!lottery buy <amount>`")
                    return
                
                bet_amount = parse_amount_helper(amount)
                
                success, message = await lottery_system.buy_ticket(
                    ctx.author.id, bet_amount, get_user_data_func, update_user_data_func
                )
                
                if success:
                    lottery_data = lottery_system.load_lottery_data()
                    embed = discord.Embed(
                        title="🎟️ Lottery Ticket Purchased!",
                        description=message,
                        color=discord.Color.green()
                    )
                    embed.add_field(name="💰 Current Pot", value=f"${lottery_data['current_pot']:,.2f}", inline=True)
                    embed.add_field(name="🎫 Entries", value=f"{len(lottery_data['entries'])}", inline=True)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ {message}")
            
            elif action == "status":
                lottery_data = lottery_system.load_lottery_data()
                embed = discord.Embed(
                    title="🎰 Daily Lottery Status",
                    color=discord.Color.gold()
                )
                embed.add_field(name="💰 Pot", value=f"${lottery_data['current_pot']:,.2f}", inline=True)
                embed.add_field(name="🎫 Entries", value=f"{len(lottery_data['entries'])}", inline=True)
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ Action must be 'buy' or 'status'!")
                
        except Exception as e:
            await ctx.send("❌ Error with lottery command!")
    
    @bot.command(name="daily_challenge", aliases=["challenge", "daily"])
    async def daily_challenge_prefix(ctx):
        """Prefix version of daily challenge"""
        try:
            challenge_data = challenge_system.get_daily_challenge()
            
            if not challenge_data['current_challenge']:
                await ctx.send("❌ No challenge available today!")
                return
            
            challenge = challenge_data['current_challenge']
            completed = str(ctx.author.id) in challenge_data['completed_users']
            
            embed = discord.Embed(
                title="🎯 Daily Challenge",
                description=challenge['title'],
                color=discord.Color.green() if completed else discord.Color.blue()
            )
            
            embed.add_field(name="📋 Goal", value=challenge['description'], inline=False)
            embed.add_field(name="🏆 Rewards", value=f"💰 ${challenge['reward_coins']:,}\n💎 {challenge['reward_gems']} gems", inline=True)
            embed.add_field(name="✅ Status", value="Completed! ✨" if completed else "In Progress...", inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading challenge!")
    
    # Background task for lottery drawing
    @tasks.loop(hours=24)
    async def daily_lottery_draw():
        """Draw lottery winner daily"""
        try:
            winner, pot = await lottery_system.draw_winner(get_user_data_func, update_user_data_func)
            
            if winner and pot > 0:
                # Announce winner in all guilds (you might want to limit this)
                try:
                    user = await bot.fetch_user(winner['user_id'])
                    
                    embed = discord.Embed(
                        title="🎉 LOTTERY WINNER!",
                        description=f"**{user.display_name}** won the daily lottery!",
                        color=discord.Color.gold()
                    )
                    embed.add_field(name="💰 Prize", value=f"${pot:,.2f}", inline=True)
                    embed.add_field(name="🎫 Entries", value=f"{winner.get('entries', 'Unknown')}", inline=True)
                    
                    # Send to all guilds (optional - you might want to configure specific channels)
                    for guild in bot.guilds:
                        # Find a general channel to send the announcement
                        for channel in guild.text_channels:
                            if channel.name in ['general', 'announcements', 'lottery']:
                                try:
                                    await channel.send(embed=embed)
                                    break
                                except:
                                    continue
                except Exception as e:
                    print(f"Error announcing lottery winner: {e}")
            
        except Exception as e:
            print(f"Error in daily lottery draw: {e}")
    
    # Start the lottery task
    daily_lottery_draw.start()
    
    return {
        'lottery': lottery_system,
        'challenges': challenge_system,
        'daily_lottery_draw': daily_lottery_draw
    }

def setup_enhanced_games(bot, get_user_data_func, update_user_data_func):
    """Setup enhanced games system for the bot"""
    
    # Add blackjack command
    @bot.tree.command(name="blackjack", description="Play blackjack with Discord UI")
    @app_commands.describe(bet="Amount to bet (minimum $10)")
    async def blackjack_slash(interaction: discord.Interaction, bet: str):
        """Play blackjack with interactive Discord UI"""
        try:
            bet_amount = parse_amount_helper(bet)
            if bet_amount < 10:
                await interaction.response.send_message("❌ Minimum bet is $10!", ephemeral=True)
                return
            
            user_data = get_user_data_func(interaction.user.id)
            if user_data.get('wallet', 0) < bet_amount:
                await interaction.response.send_message(
                    f"❌ Insufficient funds! You have ${user_data.get('wallet', 0):,.2f}",
                    ephemeral=True
                )
                return
            
            # Start blackjack game
            game = BlackjackGame(interaction.user.id, bet_amount)
            game.start_game()
            
            view = BlackjackView(game, get_user_data_func, update_user_data_func)
            embed = create_blackjack_embed(game)
            
            await interaction.response.send_message(embed=embed, view=view)
            
        except ValueError as e:
            await interaction.response.send_message(f"❌ Invalid bet amount: {e}", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ Error starting blackjack game!", ephemeral=True)
            print(f"Blackjack error: {e}")
    
    # Add prefix command for blackjack
    @bot.command(name="blackjack", aliases=["bj", "21"])
    async def blackjack_prefix(ctx, bet: str = None):
        """Prefix version of blackjack command"""
        if not bet:
            await ctx.send("Usage: `!blackjack <bet>`\nExample: `!blackjack 100`")
            return
        await ctx.send(f"Use `/blackjack bet:{bet}` to play blackjack with interactive UI!")
    
    # Add lottery command
    @bot.tree.command(name="lottery", description="Buy lottery tickets or check lottery info")
    @app_commands.describe(tickets="Number of tickets to buy (optional)")
    async def lottery_slash(interaction: discord.Interaction, tickets: int = None):
        """Buy lottery tickets or check lottery status"""
        try:
            if tickets is None:
                # Show lottery info
                embed = discord.Embed(
                    title="🎟️ Daily Lottery",
                    description="Win big with the daily lottery!",
                    color=discord.Color.gold()
                )
                embed.add_field(
                    name="🎯 How to Play",
                    value="• Buy tickets with `/lottery tickets:<number>`\n• Each ticket costs $100\n• Drawing happens daily at midnight UTC\n• Winner takes 80% of the pot!",
                    inline=False
                )
                embed.add_field(
                    name="💰 Current Pot",
                    value="$50,000 (estimated)",  # Would need to calculate actual pot
                    inline=True
                )
                embed.add_field(
                    name="🎫 Ticket Price",
                    value="$100 each",
                    inline=True
                )
                await interaction.response.send_message(embed=embed)
            else:
                # Buy tickets
                if tickets < 1 or tickets > 100:
                    await interaction.response.send_message("❌ You can buy 1-100 tickets at a time!", ephemeral=True)
                    return
                
                cost = tickets * 100
                user_data = get_user_data_func(interaction.user.id)
                
                if user_data.get('wallet', 0) < cost:
                    await interaction.response.send_message(
                        f"❌ Insufficient funds! You need ${cost:,} but have ${user_data.get('wallet', 0):,.2f}",
                        ephemeral=True
                    )
                    return
                
                # Deduct cost and add tickets (simplified)
                user_data['wallet'] -= cost
                user_data.setdefault('lottery_tickets', 0)
                user_data['lottery_tickets'] += tickets
                
                update_user_data_func(interaction.user.id, user_data)
                
                embed = discord.Embed(
                    title="🎟️ Lottery Tickets Purchased!",
                    description=f"You bought {tickets} ticket(s) for ${cost:,}!",
                    color=discord.Color.green()
                )
                embed.add_field(
                    name="🎫 Your Tickets",
                    value=f"Total: {user_data['lottery_tickets']}",
                    inline=True
                )
                embed.add_field(
                    name="💰 Remaining Balance",
                    value=f"${user_data['wallet']:,.2f}",
                    inline=True
                )
                await interaction.response.send_message(embed=embed)
                
        except Exception as e:
            await interaction.response.send_message("❌ Error with lottery!", ephemeral=True)
            print(f"Lottery error: {e}")
    
    # Add prefix command for lottery
    @bot.command(name="lottery", aliases=["lotto", "tickets"])
    async def lottery_prefix(ctx, tickets: int = None):
        """Prefix version of lottery command"""
        if tickets is None:
            await ctx.send("Use `/lottery` to check lottery info or `/lottery tickets:<number>` to buy tickets!")
        else:
            await ctx.send(f"Use `/lottery tickets:{tickets}` to buy lottery tickets!")
    
    print("Enhanced games system setup complete!")

def create_blackjack_embed(game: BlackjackGame) -> discord.Embed:
    """Create Discord embed for blackjack game"""
    player_value = game.calculate_hand_value(game.player_hand)
    dealer_value = game.calculate_hand_value(game.dealer_hand)
    
    embed = discord.Embed(
        title="🃏 Blackjack Game",
        description=f"Bet: ${game.bet_amount:,.2f}",
        color=discord.Color.blue()
    )
    
    # Player hand
    embed.add_field(
        name=f"🎴 Your Hand ({player_value})",
        value=game.format_hand(game.player_hand),
        inline=False
    )
    
    # Dealer hand (hide first card if game not over)
    if game.game_over:
        embed.add_field(
            name=f"🎴 Dealer Hand ({dealer_value})",
            value=game.format_hand(game.dealer_hand),
            inline=False
        )
    else:
        embed.add_field(
            name="🎴 Dealer Hand (?)",
            value=game.format_hand(game.dealer_hand, hide_first=True),
            inline=False
        )
    
    # Game result
    if game.game_over:
        result = game.get_result()
        if result['winner'] == 'player':
            embed.color = discord.Color.green()
            embed.add_field(
                name="🎉 You Win!",
                value=f"Won ${result['payout']:,.2f}\n{result['reason']}",
                inline=False
            )
        elif result['winner'] == 'dealer':
            embed.color = discord.Color.red()
            embed.add_field(
                name="😞 You Lose!",
                value=f"Lost ${game.bet_amount:,.2f}\n{result['reason']}",
                inline=False
            )
        else:
            embed.color = discord.Color.gold()
            embed.add_field(
                name="🤝 Push!",
                value=f"Tie game - ${result['payout']:,.2f} returned\n{result['reason']}",
                inline=False
            )
    
    return embed

