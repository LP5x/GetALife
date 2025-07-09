"""
Community and Social Features for GetAlife Bot
Includes guild banking, trading contests, voting systems, and social interactions
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
import json
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple
import random
import asyncio
import statistics

class GuildBankingSystem:
    """Guild banking and portfolio management"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.guild_data_file = os.path.join('data', 'guild_data.json')
        self.load_guild_data()
    
    def load_guild_data(self):
        """Load guild data from file"""
        os.makedirs('data', exist_ok=True)
        if os.path.exists(self.guild_data_file):
            try:
                with open(self.guild_data_file, 'r') as f:
                    self.guild_data = json.load(f)
            except:
                self.guild_data = {}
        else:
            self.guild_data = {}
    
    def save_guild_data(self):
        """Save guild data to file"""
        with open(self.guild_data_file, 'w') as f:
            json.dump(self.guild_data, f, indent=2)
    
    def get_guild_data(self, guild_id: str) -> Dict:
        """Get guild data with defaults"""
        if guild_id not in self.guild_data:
            self.guild_data[guild_id] = {
                'bank_balance': 0,
                'portfolio': {},
                'contributors': {},
                'total_contributions': 0,
                'voting_power': {},
                'investment_history': [],
            'created_at': datetime.now(timezone.utc).isoformat(),
                'managers': []
            }
            self.save_guild_data()
        return self.guild_data[guild_id]
    
    async def deposit_to_guild(self, guild_id: str, user_id: str, amount: float) -> bool:
        """Deposit money to guild bank"""
        try:
            guild_data = self.get_guild_data(guild_id)
            
            # Update guild balance
            guild_data['bank_balance'] += amount
            
            # Track user contributions
            if user_id not in guild_data['contributors']:
                guild_data['contributors'][user_id] = 0
            guild_data['contributors'][user_id] += amount
            guild_data['total_contributions'] += amount
            
            # Calculate voting power (contribution percentage)
            for contrib_user, contrib_amount in guild_data['contributors'].items():
                guild_data['voting_power'][contrib_user] = (contrib_amount / guild_data['total_contributions']) * 100
            
            # Log the transaction
            guild_data['investment_history'].append({
                'type': 'deposit',
                'user_id': user_id,
                'amount': amount,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'balance_after': guild_data['bank_balance']
            })
            
            self.save_guild_data()
            return True
            
        except Exception as e:
            print(f"Error depositing to guild: {e}")
            return False
    
    async def guild_invest(self, guild_id: str, symbol: str, amount: float, price: float) -> bool:
        """Invest guild funds in stocks"""
        try:
            guild_data = self.get_guild_data(guild_id)
            
            if guild_data['bank_balance'] < amount:
                return False
            
            # Calculate shares
            shares = amount / price
            
            # Update guild balance and portfolio
            guild_data['bank_balance'] -= amount
            
            if symbol not in guild_data['portfolio']:
                guild_data['portfolio'][symbol] = 0
            guild_data['portfolio'][symbol] += shares
            
            # Log the investment
            guild_data['investment_history'].append({
                'type': 'buy',
                'symbol': symbol,
                'amount': amount,
                'shares': shares,
                'price': price,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'balance_after': guild_data['bank_balance']
            })
            
            self.save_guild_data()
            return True
            
        except Exception as e:
            print(f"Error investing guild funds: {e}")
            return False
    
    async def guild_sell(self, guild_id: str, symbol: str, shares: float, price: float) -> bool:
        """Sell guild stocks"""
        try:
            guild_data = self.get_guild_data(guild_id)
            
            if symbol not in guild_data['portfolio'] or guild_data['portfolio'][symbol] < shares:
                return False
            
            # Calculate sale value
            sale_value = shares * price
            
            # Update guild balance and portfolio
            guild_data['bank_balance'] += sale_value
            guild_data['portfolio'][symbol] -= shares
            
            # Remove symbol if no shares left
            if guild_data['portfolio'][symbol] <= 0:
                del guild_data['portfolio'][symbol]
            
            # Log the sale
            guild_data['investment_history'].append({
                'type': 'sell',
                'symbol': symbol,
                'amount': sale_value,
                'shares': shares,
                'price': price,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'balance_after': guild_data['bank_balance']
            })
            
            self.save_guild_data()
            return True
            
        except Exception as e:
            print(f"Error selling guild stocks: {e}")
            return False
    
    def get_guild_portfolio_value(self, guild_id: str, stock_prices: Dict[str, float]) -> float:
        """Calculate total guild portfolio value"""
        guild_data = self.get_guild_data(guild_id)
        total_value = guild_data['bank_balance']
        
        for symbol, shares in guild_data['portfolio'].items():
            if symbol in stock_prices:
                total_value += shares * stock_prices[symbol]
        
        return total_value

class TradingContestSystem:
    """Trading contest management"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.contest_data_file = os.path.join('data', 'contests.json')
        self.load_contest_data()
    
    def load_contest_data(self):
        """Load contest data from file"""
        os.makedirs('data', exist_ok=True)
        if os.path.exists(self.contest_data_file):
            try:
                with open(self.contest_data_file, 'r') as f:
                    self.contest_data = json.load(f)
            except:
                self.contest_data = {}
        else:
            self.contest_data = {}
    
    def save_contest_data(self):
        """Save contest data to file"""
        with open(self.contest_data_file, 'w') as f:
            json.dump(self.contest_data, f, indent=2)
    
    async def create_contest(self, guild_id: str, name: str, duration_days: int, entry_fee: float, prize_pool: float) -> str:
        """Create a new trading contest"""
        try:
            contest_id = f"{guild_id}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
            
            end_date = datetime.now(timezone.utc) + timedelta(days=duration_days)
            
            self.contest_data[contest_id] = {
                'name': name,
                'guild_id': guild_id,
                'start_date': datetime.now(timezone.utc).isoformat(),
                'end_date': end_date.isoformat(),
                'entry_fee': entry_fee,
                'prize_pool': prize_pool,
                'participants': {},
                'status': 'active',
                'leaderboard': [],
                'winner': None,
                'rules': {
                    'starting_balance': 10000,
                    'max_trades_per_day': 10,
                    'allowed_symbols': []  # Empty means all symbols allowed
                }
            }
            
            self.save_contest_data()
            return contest_id
            
        except Exception as e:
            print(f"Error creating contest: {e}")
            return None
    
    async def join_contest(self, contest_id: str, user_id: str) -> bool:
        """Join a trading contest"""
        try:
            if contest_id not in self.contest_data:
                return False
            
            contest = self.contest_data[contest_id]
            
            if contest['status'] != 'active':
                return False
            
            if user_id in contest['participants']:
                return False  # Already joined
            
            # Initialize participant data
            contest['participants'][user_id] = {
                'balance': contest['rules']['starting_balance'],
                'portfolio': {},
                'trades': [],
                'join_date': datetime.now(timezone.utc).isoformat(),
                'daily_trades': 0,
                'last_trade_date': None,
                'total_return': 0,
                'best_trade': 0,
                'worst_trade': 0
            }
            
            self.save_contest_data()
            return True
            
        except Exception as e:
            print(f"Error joining contest: {e}")
            return False
    
    async def contest_trade(self, contest_id: str, user_id: str, action: str, symbol: str, shares: float, price: float) -> bool:
        """Execute a trade in contest"""
        try:
            if contest_id not in self.contest_data:
                return False
            
            contest = self.contest_data[contest_id]
            
            if user_id not in contest['participants']:
                return False
            
            participant = contest['participants'][user_id]
            
            # Check daily trade limit
            today = datetime.now(timezone.utc).date().isoformat()
            if participant['last_trade_date'] != today:
                participant['daily_trades'] = 0
                participant['last_trade_date'] = today
            
            if participant['daily_trades'] >= contest['rules']['max_trades_per_day']:
                return False
            
            # Execute trade
            trade_value = shares * price
            
            if action == 'buy':
                if participant['balance'] < trade_value:
                    return False
                
                participant['balance'] -= trade_value
                if symbol not in participant['portfolio']:
                    participant['portfolio'][symbol] = 0
                participant['portfolio'][symbol] += shares
                
            elif action == 'sell':
                if symbol not in participant['portfolio'] or participant['portfolio'][symbol] < shares:
                    return False
                
                participant['balance'] += trade_value
                participant['portfolio'][symbol] -= shares
                if participant['portfolio'][symbol] <= 0:
                    del participant['portfolio'][symbol]
            
            # Log the trade
            participant['trades'].append({
                'action': action,
                'symbol': symbol,
                'shares': shares,
                'price': price,
                'value': trade_value,
                'timestamp': datetime.now(timezone.utc).isoformat()
            })
            
            participant['daily_trades'] += 1
            
            self.save_contest_data()
            return True
            
        except Exception as e:
            print(f"Error executing contest trade: {e}")
            return False
    
    def calculate_contest_standings(self, contest_id: str, stock_prices: Dict[str, float]) -> List[Dict]:
        """Calculate contest leaderboard"""
        if contest_id not in self.contest_data:
            return []
        
        contest = self.contest_data[contest_id]
        standings = []
        
        for user_id, participant in contest['participants'].items():
            # Calculate current portfolio value
            portfolio_value = participant['balance']
            for symbol, shares in participant['portfolio'].items():
                if symbol in stock_prices:
                    portfolio_value += shares * stock_prices[symbol]
            
            # Calculate return percentage
            starting_balance = contest['rules']['starting_balance']
            total_return = ((portfolio_value - starting_balance) / starting_balance) * 100
            
            standings.append({
                'user_id': user_id,
                'portfolio_value': portfolio_value,
                'total_return': total_return,
                'trades_count': len(participant['trades']),
                'cash_balance': participant['balance']
            })
        
        # Sort by portfolio value (descending)
        standings.sort(key=lambda x: x['portfolio_value'], reverse=True)
        
        return standings

class VotingSystem:
    """Guild voting system for investment decisions"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.vote_data_file = os.path.join('data', 'votes.json')
        self.load_vote_data()
    
    def load_vote_data(self):
        """Load voting data from file"""
        os.makedirs('data', exist_ok=True)
        if os.path.exists(self.vote_data_file):
            try:
                with open(self.vote_data_file, 'r') as f:
                    self.vote_data = json.load(f)
            except:
                self.vote_data = {}
        else:
            self.vote_data = {}
    
    def save_vote_data(self):
        """Save voting data to file"""
        with open(self.vote_data_file, 'w') as f:
            json.dump(self.vote_data, f, indent=2)
    
    async def create_vote(self, guild_id: str, creator_id: str, title: str, description: str, options: List[str], duration_hours: int = 24) -> str:
        """Create a new vote"""
        try:
            vote_id = f"{guild_id}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
            
            end_time = datetime.now(timezone.utc) + timedelta(hours=duration_hours)
            
            self.vote_data[vote_id] = {
                'guild_id': guild_id,
                'creator_id': creator_id,
                'title': title,
                'description': description,
                'options': options,
                'votes': {},  # user_id: option_index
                'vote_weights': {},  # user_id: weight
                'start_time': datetime.now(timezone.utc).isoformat(),
                'end_time': end_time.isoformat(),
                'status': 'active',
                'results': {}
            }
            
            self.save_vote_data()
            return vote_id
            
        except Exception as e:
            print(f"Error creating vote: {e}")
            return None
    
    async def cast_vote(self, vote_id: str, user_id: str, option_index: int, weight: float = 1.0) -> bool:
        """Cast a vote"""
        try:
            if vote_id not in self.vote_data:
                return False
            
            vote = self.vote_data[vote_id]
            
            if vote['status'] != 'active':
                return False
            
            if datetime.now(timezone.utc) > datetime.fromisoformat(vote['end_time']):
                vote['status'] = 'expired'
                self.save_vote_data()
                return False
            
            if option_index < 0 or option_index >= len(vote['options']):
                return False
            
            vote['votes'][user_id] = option_index
            vote['vote_weights'][user_id] = weight
            
            self.save_vote_data()
            return True
            
        except Exception as e:
            print(f"Error casting vote: {e}")
            return False
    
    def get_vote_results(self, vote_id: str) -> Dict:
        """Get vote results"""
        if vote_id not in self.vote_data:
            return {}
        
        vote = self.vote_data[vote_id]
        
        # Calculate weighted results
        option_votes = {i: 0 for i in range(len(vote['options']))}
        total_weight = 0
        
        for user_id, option_index in vote['votes'].items():
            weight = vote['vote_weights'].get(user_id, 1.0)
            option_votes[option_index] += weight
            total_weight += weight
        
        # Calculate percentages
        results = {}
        for i, option in enumerate(vote['options']):
            vote_count = option_votes[i]
            percentage = (vote_count / total_weight * 100) if total_weight > 0 else 0
            results[option] = {
                'votes': vote_count,
                'percentage': percentage
            }
        
        return results

class SocialInteractionSystem:
    """Social features like user profiles and activity tracking"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.social_data_file = os.path.join('data', 'social_data.json')
        self.load_social_data()
    
    def load_social_data(self):
        """Load social data from file"""
        os.makedirs('data', exist_ok=True)
        if os.path.exists(self.social_data_file):
            try:
                with open(self.social_data_file, 'r') as f:
                    self.social_data = json.load(f)
            except:
                self.social_data = {}
        else:
            self.social_data = {}
    
    def save_social_data(self):
        """Save social data to file"""
        with open(self.social_data_file, 'w') as f:
            json.dump(self.social_data, f, indent=2)
    
    def get_user_profile(self, user_id: str) -> Dict:
        """Get user social profile"""
        if user_id not in self.social_data:
            self.social_data[user_id] = {
                'bio': '',
                'favorite_stocks': [],
                'trading_style': '',
                'followers': [],
                'following': [],
                'activity_log': [],
                'public_portfolio': False,
                'join_date': datetime.now(timezone.utc).isoformat(),
                'last_active': datetime.now(timezone.utc).isoformat()
            }
            self.save_social_data()
        return self.social_data[user_id]
    
    async def follow_user(self, follower_id: str, target_id: str) -> bool:
        """Follow another user"""
        try:
            if follower_id == target_id:
                return False
            
            follower_profile = self.get_user_profile(follower_id)
            target_profile = self.get_user_profile(target_id)
            
            if target_id not in follower_profile['following']:
                follower_profile['following'].append(target_id)
            
            if follower_id not in target_profile['followers']:
                target_profile['followers'].append(follower_id)
            
            self.save_social_data()
            return True
            
        except Exception as e:
            print(f"Error following user: {e}")
            return False
    
    async def unfollow_user(self, follower_id: str, target_id: str) -> bool:
        """Unfollow a user"""
        try:
            follower_profile = self.get_user_profile(follower_id)
            target_profile = self.get_user_profile(target_id)
            
            if target_id in follower_profile['following']:
                follower_profile['following'].remove(target_id)
            
            if follower_id in target_profile['followers']:
                target_profile['followers'].remove(follower_id)
            
            self.save_social_data()
            return True
            
        except Exception as e:
            print(f"Error unfollowing user: {e}")
            return False
    
    def log_user_activity(self, user_id: str, activity_type: str, description: str):
        """Log user activity"""
        try:
            profile = self.get_user_profile(user_id)
            
            activity = {
                'type': activity_type,
                'description': description,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            profile['activity_log'].append(activity)
            profile['last_active'] = datetime.now(timezone.utc).isoformat()
            
            # Keep only last 100 activities
            if len(profile['activity_log']) > 100:
                profile['activity_log'] = profile['activity_log'][-100:]
            
            self.save_social_data()
            
        except Exception as e:
            print(f"Error logging user activity: {e}")

def setup_community_features(bot, get_user_data_func, update_user_data_func, db_ref, get_stock_price_func):
    """Setup community features"""
    
    # Initialize systems
    guild_banking = GuildBankingSystem(bot, db_ref)
    contest_system = TradingContestSystem(bot, db_ref)
    voting_system = VotingSystem(bot, db_ref)
    social_system = SocialInteractionSystem(bot, db_ref)
    
    @bot.tree.command(name="guild_portfolio", description="View guild portfolio and bank balance")
    async def guild_portfolio(interaction: discord.Interaction):
        """View guild portfolio"""
        try:
            guild_id = str(interaction.guild_id)
            guild_data = guild_banking.get_guild_data(guild_id)
            
            embed = discord.Embed(
                title=f"🏦 {interaction.guild.name} Portfolio",
                description="Guild bank and investment overview",
                color=discord.Color.blue()
            )
            
            # Bank balance
            embed.add_field(
                name="💰 Bank Balance",
                value=f"${guild_data['bank_balance']:,.2f}",
                inline=True
            )
            
            # Portfolio
            if guild_data['portfolio']:
                portfolio_text = []
                total_portfolio_value = 0
                
                for symbol, shares in guild_data['portfolio'].items():
                    # Get current price (you'd implement get_stock_price_func)
                    try:
                        current_price = await get_stock_price_func(symbol)
                        if current_price:
                            value = shares * current_price
                            total_portfolio_value += value
                            portfolio_text.append(f"**{symbol}:** {shares:.2f} shares @ ${current_price:.2f} = ${value:,.2f}")
                    except:
                        portfolio_text.append(f"**{symbol}:** {shares:.2f} shares")
                
                embed.add_field(
                    name="📊 Portfolio Holdings",
                    value="\n".join(portfolio_text) if portfolio_text else "No holdings",
                    inline=False
                )
                
                embed.add_field(
                    name="💎 Total Portfolio Value",
                    value=f"${total_portfolio_value:,.2f}",
                    inline=True
                )
            
            # Contributors
            if guild_data['contributors']:
                top_contributors = sorted(guild_data['contributors'].items(), key=lambda x: x[1], reverse=True)[:5]
                contributor_text = []
                
                for user_id, amount in top_contributors:
                    try:
                        user = await bot.fetch_user(int(user_id))
                        voting_power = guild_data['voting_power'].get(user_id, 0)
                        contributor_text.append(f"**{user.display_name}:** ${amount:,.2f} ({voting_power:.1f}%)")
                    except:
                        contributor_text.append(f"**User {user_id}:** ${amount:,.2f}")
                
                embed.add_field(
                    name="🤝 Top Contributors",
                    value="\n".join(contributor_text),
                    inline=False
                )
            
            embed.set_footer(text=f"Total Contributions: ${guild_data['total_contributions']:,.2f}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error viewing guild portfolio: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="contest_create", description="Create a new trading contest")
    @app_commands.describe(
        name="Contest name",
        duration="Duration in days",
        entry_fee="Entry fee per participant",
        prize_pool="Total prize pool"
    )
    async def contest_create(interaction: discord.Interaction, name: str, duration: int, entry_fee: float, prize_pool: float):
        """Create trading contest"""
        try:
            if not interaction.user.guild_permissions.manage_channels:
                await interaction.response.send_message("❌ You need 'Manage Channels' permission to create contests.", ephemeral=True)
                return
            
            if duration < 1 or duration > 30:
                await interaction.response.send_message("❌ Contest duration must be between 1 and 30 days.", ephemeral=True)
                return
            
            contest_id = await contest_system.create_contest(
                str(interaction.guild_id),
                name,
                duration,
                entry_fee,
                prize_pool
            )
            
            if contest_id:
                embed = discord.Embed(
                    title="🏆 Trading Contest Created",
                    description=f"**{name}** has been created!",
                    color=discord.Color.gold()
                )
                
                embed.add_field(name="📅 Duration", value=f"{duration} days", inline=True)
                embed.add_field(name="💰 Entry Fee", value=f"${entry_fee:,.2f}", inline=True)
                embed.add_field(name="🎁 Prize Pool", value=f"${prize_pool:,.2f}", inline=True)
                embed.add_field(name="🆔 Contest ID", value=f"`{contest_id}`", inline=False)
                embed.add_field(name="📝 How to Join", value="Use `/contest_join` to participate!", inline=False)
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("❌ Failed to create contest.", ephemeral=True)
                
        except Exception as e:
            await interaction.response.send_message(f"❌ Error creating contest: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="vote_create", description="Create a guild investment vote")
    @app_commands.describe(
        title="Vote title",
        description="Vote description",
        options="Comma-separated options",
        duration="Duration in hours (default: 24)"
    )
    async def vote_create(interaction: discord.Interaction, title: str, description: str, options: str, duration: Optional[int] = 24):
        """Create a guild vote"""
        try:
            option_list = [opt.strip() for opt in options.split(',')]
            
            if len(option_list) < 2:
                await interaction.response.send_message("❌ You must provide at least 2 options.", ephemeral=True)
                return
            
            if len(option_list) > 10:
                await interaction.response.send_message("❌ Maximum 10 options allowed.", ephemeral=True)
                return
            
            vote_id = await voting_system.create_vote(
                str(interaction.guild_id),
                str(interaction.user.id),
                title,
                description,
                option_list,
                duration
            )
            
            if vote_id:
                embed = discord.Embed(
                    title="🗳️ Vote Created",
                    description=f"**{title}**\n{description}",
                    color=discord.Color.blue()
                )
                
                options_text = []
                for i, option in enumerate(option_list):
                    options_text.append(f"{i+1}. {option}")
                
                embed.add_field(name="Options", value="\n".join(options_text), inline=False)
                embed.add_field(name="Duration", value=f"{duration} hours", inline=True)
                embed.add_field(name="Vote ID", value=f"`{vote_id}`", inline=True)
                embed.add_field(name="How to Vote", value="Use `/vote_cast` to participate!", inline=False)
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("❌ Failed to create vote.", ephemeral=True)
                
        except Exception as e:
            await interaction.response.send_message(f"❌ Error creating vote: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="profile", description="View or edit your trading profile")
    @app_commands.describe(
        user="User to view profile (optional)",
        bio="Update your bio (optional)",
        trading_style="Update your trading style (optional)",
        public_portfolio="Make portfolio public (true/false, optional)"
    )
    async def profile(interaction: discord.Interaction, user: Optional[discord.Member] = None, bio: Optional[str] = None, trading_style: Optional[str] = None, public_portfolio: Optional[bool] = None):
        """View or edit user profile"""
        try:
            target_user = user or interaction.user
            user_id = str(target_user.id)
            
            # If updating own profile
            if target_user == interaction.user and (bio or trading_style or public_portfolio is not None):
                profile = social_system.get_user_profile(user_id)
                
                if bio:
                    profile['bio'] = bio[:500]  # Limit bio length
                if trading_style:
                    profile['trading_style'] = trading_style[:100]
                if public_portfolio is not None:
                    profile['public_portfolio'] = public_portfolio
                
                social_system.save_social_data()
                await interaction.response.send_message("✅ Profile updated successfully!", ephemeral=True)
                return
            
            # View profile
            profile = social_system.get_user_profile(user_id)
            
            embed = discord.Embed(
                title=f"👤 {target_user.display_name}'s Profile",
                color=discord.Color.blue()
            )
            
            if profile['bio']:
                embed.add_field(name="📝 Bio", value=profile['bio'], inline=False)
            
            if profile['trading_style']:
                embed.add_field(name="📊 Trading Style", value=profile['trading_style'], inline=True)
            
            embed.add_field(name="👥 Followers", value=str(len(profile['followers'])), inline=True)
            embed.add_field(name="👁️ Following", value=str(len(profile['following'])), inline=True)
            
            if profile['favorite_stocks']:
                embed.add_field(name="⭐ Favorite Stocks", value=", ".join(profile['favorite_stocks'][:10]), inline=False)
            
            # Recent activity
            if profile['activity_log']:
                recent_activities = profile['activity_log'][-3:]
                activity_text = []
                for activity in recent_activities:
                    timestamp = datetime.fromisoformat(activity['timestamp'])
                    activity_text.append(f"• {activity['description']} ({timestamp.strftime('%m/%d %H:%M')})")
                
                embed.add_field(name="📈 Recent Activity", value="\n".join(activity_text), inline=False)
            
            join_date = datetime.fromisoformat(profile['join_date'])
            embed.set_footer(text=f"Member since {join_date.strftime('%B %d, %Y')}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error viewing profile: {str(e)}", ephemeral=True)
    
    return {
        'guild_banking': guild_banking,
        'contest_system': contest_system,
        'voting_system': voting_system,
        'social_system': social_system
    }

