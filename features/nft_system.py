"""
NFT and Collectibles System for GetAlife Bot
Includes trading cards, loot boxes, fusion system, and NFT marketplace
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
from enum import Enum
import hashlib

class NFTRarity(Enum):
    """NFT rarity levels"""
    COMMON = {"name": "Common", "color": 0x808080, "multiplier": 1.0, "emoji": "🟫"}
    UNCOMMON = {"name": "Uncommon", "color": 0x00FF00, "multiplier": 1.5, "emoji": "🟢"}
    RARE = {"name": "Rare", "color": 0x0080FF, "multiplier": 2.5, "emoji": "🔵"}
    EPIC = {"name": "Epic", "color": 0x8000FF, "multiplier": 4.0, "emoji": "🟣"}
    LEGENDARY = {"name": "Legendary", "color": 0xFFD700, "multiplier": 6.0, "emoji": "🟡"}
    MYTHIC = {"name": "Mythic", "color": 0xFF4500, "multiplier": 10.0, "emoji": "🔴"}

class NFTType(Enum):
    """Types of NFTs"""
    TRADING_CARD = "trading_card"
    STOCK_SYMBOL = "stock_symbol"
    ACHIEVEMENT_BADGE = "achievement_badge"
    SPECIAL_EVENT = "special_event"
    COMPANY_LOGO = "company_logo"

class NFTSystem:
    """Main NFT system management"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.nft_data_file = os.path.join('data', 'nft_data.json')
        self.marketplace_file = os.path.join('data', 'nft_marketplace.json')
        self.load_nft_data()
        self.load_marketplace_data()
        self.initialize_base_nfts()
    
    def load_nft_data(self):
        """Load NFT data from file"""
        os.makedirs('data', exist_ok=True)
        if os.path.exists(self.nft_data_file):
            try:
                with open(self.nft_data_file, 'r') as f:
                    self.nft_data = json.load(f)
            except:
                self.nft_data = {}
        else:
            self.nft_data = {}
    
    def load_marketplace_data(self):
        """Load marketplace data from file"""
        if os.path.exists(self.marketplace_file):
            try:
                with open(self.marketplace_file, 'r') as f:
                    self.marketplace_data = json.load(f)
            except:
                self.marketplace_data = {'listings': {}, 'auctions': {}, 'sales_history': []}
        else:
            self.marketplace_data = {'listings': {}, 'auctions': {}, 'sales_history': []}
    
    def save_nft_data(self):
        """Save NFT data to file"""
        with open(self.nft_data_file, 'w') as f:
            json.dump(self.nft_data, f, indent=2)
    
    def save_marketplace_data(self):
        """Save marketplace data to file"""
        with open(self.marketplace_file, 'w') as f:
            json.dump(self.marketplace_data, f, indent=2)
    
    def initialize_base_nfts(self):
        """Initialize base NFT templates"""
        if 'templates' not in self.nft_data:
            self.nft_data['templates'] = {}
        
        # Stock symbol NFTs
        stock_symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX']
        for symbol in stock_symbols:
            template_id = f"stock_{symbol.lower()}"
            if template_id not in self.nft_data['templates']:
                self.nft_data['templates'][template_id] = {
                    'name': f"{symbol} Stock Card",
                    'description': f"Official {symbol} trading card",
                    'type': NFTType.STOCK_SYMBOL.value,
                    'symbol': symbol,
                    'base_rarity': NFTRarity.COMMON.name,
                    'image_url': f"https://example.com/stocks/{symbol.lower()}.png",
                    'properties': {
                        'symbol': symbol,
                        'category': 'tech' if symbol in ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX'] else 'other'
                    }
                }
        
        # Achievement badges
        achievements = [
            {'id': 'first_trade', 'name': 'First Trade', 'description': 'Made your first trade'},
            {'id': 'millionaire', 'name': 'Millionaire', 'description': 'Reached $1,000,000 portfolio value'},
            {'id': 'diamond_hands', 'name': 'Diamond Hands', 'description': 'Held a stock for over 30 days'},
            {'id': 'day_trader', 'name': 'Day Trader', 'description': 'Made 10 trades in one day'},
        ]
        
        for achievement in achievements:
            template_id = f"badge_{achievement['id']}"
            if template_id not in self.nft_data['templates']:
                self.nft_data['templates'][template_id] = {
                    'name': achievement['name'],
                    'description': achievement['description'],
                    'type': NFTType.ACHIEVEMENT_BADGE.value,
                    'base_rarity': NFTRarity.RARE.name,
                    'image_url': f"https://example.com/badges/{achievement['id']}.png",
                    'properties': {
                        'achievement_id': achievement['id']
                    }
                }
        
        self.save_nft_data()
    
    def generate_nft_id(self) -> str:
        """Generate unique NFT ID"""
        timestamp = datetime.utcnow().isoformat()
        random_str = str(random.randint(10000, 99999))
        return hashlib.sha256(f"{timestamp}_{random_str}".encode()).hexdigest()[:16]
    
    def create_nft(self, template_id: str, owner_id: str, rarity: NFTRarity = None) -> Dict:
        """Create a new NFT from template"""
        if template_id not in self.nft_data['templates']:
            return None
        
        template = self.nft_data['templates'][template_id]
        nft_id = self.generate_nft_id()
        
        # Determine rarity
        if rarity is None:
            # Random rarity with weights
            rarity_weights = [50, 25, 15, 7, 2, 1]  # Common to Mythic
            chosen_rarity = random.choices(list(NFTRarity), weights=rarity_weights)[0]
        else:
            chosen_rarity = rarity
        
        nft = {
            'id': nft_id,
            'template_id': template_id,
            'name': template['name'],
            'description': template['description'],
            'type': template['type'],
            'rarity': chosen_rarity.name,
            'owner_id': owner_id,
            'created_at': datetime.utcnow().isoformat(),
            'properties': template['properties'].copy(),
            'image_url': template['image_url'],
            'level': 1,
            'experience': 0,
            'fusion_count': 0,
            'trade_history': []
        }
        
        # Add to user's collection
        if 'collections' not in self.nft_data:
            self.nft_data['collections'] = {}
        
        if owner_id not in self.nft_data['collections']:
            self.nft_data['collections'][owner_id] = []
        
        self.nft_data['collections'][owner_id].append(nft)
        self.save_nft_data()
        
        return nft
    
    def get_user_nfts(self, user_id: str) -> List[Dict]:
        """Get all NFTs owned by user"""
        if 'collections' not in self.nft_data:
            return []
        
        return self.nft_data['collections'].get(user_id, [])
    
    def find_nft(self, nft_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """Find NFT and its owner"""
        if 'collections' not in self.nft_data:
            return None, None
        
        for owner_id, nfts in self.nft_data['collections'].items():
            for nft in nfts:
                if nft['id'] == nft_id:
                    return nft, owner_id
        
        return None, None
    
    def transfer_nft(self, nft_id: str, from_user: str, to_user: str) -> bool:
        """Transfer NFT between users"""
        try:
            if 'collections' not in self.nft_data:
                return False
            
            # Find and remove from sender
            if from_user not in self.nft_data['collections']:
                return False
            
            nft_to_transfer = None
            for i, nft in enumerate(self.nft_data['collections'][from_user]):
                if nft['id'] == nft_id:
                    nft_to_transfer = self.nft_data['collections'][from_user].pop(i)
                    break
            
            if not nft_to_transfer:
                return False
            
            # Add to receiver
            if to_user not in self.nft_data['collections']:
                self.nft_data['collections'][to_user] = []
            
            nft_to_transfer['owner_id'] = to_user
            nft_to_transfer['trade_history'].append({
                'from': from_user,
                'to': to_user,
                'timestamp': datetime.utcnow().isoformat(),
                'type': 'transfer'
            })
            
            self.nft_data['collections'][to_user].append(nft_to_transfer)
            self.save_nft_data()
            
            return True
            
        except Exception as e:
            print(f"Error transferring NFT: {e}")
            return False

class LootBoxSystem:
    """Loot box system for NFTs"""
    
    def __init__(self, nft_system):
        self.nft_system = nft_system
        self.loot_box_types = {
            'basic': {
                'name': 'Basic Pack',
                'cost': 100,
                'currency': 'coins',
                'contents': 3,
                'rarity_weights': [60, 25, 10, 4, 1, 0],  # Common to Mythic
                'guaranteed_rare': False
            },
            'premium': {
                'name': 'Premium Pack',
                'cost': 50,
                'currency': 'gems',
                'contents': 5,
                'rarity_weights': [30, 35, 20, 10, 4, 1],
                'guaranteed_rare': True
            },
            'legendary': {
                'name': 'Legendary Pack',
                'cost': 200,
                'currency': 'gems',
                'contents': 10,
                'rarity_weights': [10, 20, 30, 25, 10, 5],
                'guaranteed_rare': True
            }
        }
    
    async def open_loot_box(self, user_id: str, box_type: str) -> List[Dict]:
        """Open a loot box and return NFTs"""
        if box_type not in self.loot_box_types:
            return []
        
        box_config = self.loot_box_types[box_type]
        rewards = []
        
        # Get available templates
        templates = list(self.nft_system.nft_data['templates'].keys())
        
        for i in range(box_config['contents']):
            # Select template
            template_id = random.choice(templates)
            
            # Determine rarity
            weights = box_config['rarity_weights']
            if i == 0 and box_config['guaranteed_rare']:
                # First item guaranteed rare or better
                weights = [0, 0, 40, 30, 20, 10]
            
            rarity = random.choices(list(NFTRarity), weights=weights)[0]
            
            # Create NFT
            nft = self.nft_system.create_nft(template_id, user_id, rarity)
            if nft:
                rewards.append(nft)
        
        return rewards

class FusionSystem:
    """NFT fusion system"""
    
    def __init__(self, nft_system):
        self.nft_system = nft_system
        self.fusion_recipes = {
            'rarity_upgrade': {
                'ingredients': 3,  # Number of same rarity NFTs needed
                'success_rate': 0.7,
                'cost': 500,  # Gem cost
                'description': 'Fuse 3 NFTs of same rarity for chance at higher rarity'
            },
            'level_boost': {
                'ingredients': 2,  # Two NFTs of same type
                'success_rate': 0.9,
                'cost': 100,
                'description': 'Fuse 2 NFTs of same type to boost level'
            }
        }
    
    def can_fuse(self, nft_ids: List[str], recipe_type: str) -> Tuple[bool, str]:
        """Check if NFTs can be fused"""
        if recipe_type not in self.fusion_recipes:
            return False, "Invalid recipe type"
        
        recipe = self.fusion_recipes[recipe_type]
        
        if len(nft_ids) != recipe['ingredients']:
            return False, f"Need exactly {recipe['ingredients']} NFTs for this recipe"
        
        # Get NFTs
        nfts = []
        for nft_id in nft_ids:
            nft, owner = self.nft_system.find_nft(nft_id)
            if not nft:
                return False, f"NFT {nft_id} not found"
            nfts.append(nft)
        
        # Check recipe-specific requirements
        if recipe_type == 'rarity_upgrade':
            # All must be same rarity
            rarities = [nft['rarity'] for nft in nfts]
            if len(set(rarities)) != 1:
                return False, "All NFTs must be same rarity for upgrade fusion"
            
            # Can't upgrade Mythic
            if rarities[0] == NFTRarity.MYTHIC.name:
                return False, "Cannot upgrade Mythic rarity NFTs"
        
        elif recipe_type == 'level_boost':
            # Must be same type
            types = [nft['type'] for nft in nfts]
            if len(set(types)) != 1:
                return False, "NFTs must be same type for level boost fusion"
        
        return True, "Fusion possible"
    
    async def fuse_nfts(self, user_id: str, nft_ids: List[str], recipe_type: str) -> Tuple[bool, str, Optional[Dict]]:
        """Attempt to fuse NFTs"""
        can_fuse, message = self.can_fuse(nft_ids, recipe_type)
        if not can_fuse:
            return False, message, None
        
        recipe = self.fusion_recipes[recipe_type]
        
        # Check success rate
        if random.random() > recipe['success_rate']:
            # Fusion failed, consume materials
            for nft_id in nft_ids:
                nft, owner = self.nft_system.find_nft(nft_id)
                if owner == user_id:
                    # Remove NFT (fusion failed)
                    self.nft_system.nft_data['collections'][user_id] = [
                        n for n in self.nft_system.nft_data['collections'][user_id] 
                        if n['id'] != nft_id
                    ]
            
            self.nft_system.save_nft_data()
            return False, "Fusion failed! Materials consumed.", None
        
        # Fusion succeeded
        nfts = []
        for nft_id in nft_ids:
            nft, owner = self.nft_system.find_nft(nft_id)
            nfts.append(nft)
            # Remove original NFTs
            self.nft_system.nft_data['collections'][user_id] = [
                n for n in self.nft_system.nft_data['collections'][user_id] 
                if n['id'] != nft_id
            ]
        
        # Create new NFT based on recipe
        result_nft = None
        if recipe_type == 'rarity_upgrade':
            # Upgrade to next rarity
            current_rarity = NFTRarity[nfts[0]['rarity']]
            rarity_list = list(NFTRarity)
            current_index = rarity_list.index(current_rarity)
            
            if current_index < len(rarity_list) - 1:
                new_rarity = rarity_list[current_index + 1]
            else:
                new_rarity = current_rarity
            
            # Use template from first NFT
            template_id = nfts[0]['template_id']
            result_nft = self.nft_system.create_nft(template_id, user_id, new_rarity)
            
        elif recipe_type == 'level_boost':
            # Keep first NFT but boost its level
            base_nft = nfts[0].copy()
            base_nft['level'] += 1
            base_nft['fusion_count'] += 1
            base_nft['experience'] += sum(nft.get('experience', 0) for nft in nfts[1:])
            
            # Add back to collection
            self.nft_system.nft_data['collections'][user_id].append(base_nft)
            result_nft = base_nft
        
        self.nft_system.save_nft_data()
        return True, "Fusion successful!", result_nft

class NFTMarketplace:
    """NFT marketplace for trading"""
    
    def __init__(self, nft_system):
        self.nft_system = nft_system
    
    def create_listing(self, user_id: str, nft_id: str, price: float, currency: str = 'coins') -> bool:
        """Create a marketplace listing"""
        try:
            nft, owner = self.nft_system.find_nft(nft_id)
            if not nft or owner != user_id:
                return False
            
            listing_id = self.nft_system.generate_nft_id()
            
            self.nft_system.marketplace_data['listings'][listing_id] = {
                'id': listing_id,
                'nft_id': nft_id,
                'seller_id': user_id,
                'price': price,
                'currency': currency,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'status': 'active'
            }
            
            self.nft_system.save_marketplace_data()
            return True
            
        except Exception as e:
            print(f"Error creating listing: {e}")
            return False
    
    def create_auction(self, user_id: str, nft_id: str, starting_price: float, duration_hours: int = 24) -> bool:
        """Create an auction"""
        try:
            nft, owner = self.nft_system.find_nft(nft_id)
            if not nft or owner != user_id:
                return False
            
            auction_id = self.nft_system.generate_nft_id()
            end_time = datetime.now(timezone.utc) + timedelta(hours=duration_hours)
            
            self.nft_system.marketplace_data['auctions'][auction_id] = {
                'id': auction_id,
                'nft_id': nft_id,
                'seller_id': user_id,
                'starting_price': starting_price,
                'current_bid': starting_price,
                'highest_bidder': None,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'end_time': end_time.isoformat(),
                'status': 'active',
                'bids': []
            }
            
            self.nft_system.save_marketplace_data()
            return True
            
        except Exception as e:
            print(f"Error creating auction: {e}")
            return False
    
    def place_bid(self, auction_id: str, bidder_id: str, bid_amount: float) -> Tuple[bool, str]:
        """Place a bid on an auction"""
        try:
            if auction_id not in self.nft_system.marketplace_data['auctions']:
                return False, "Auction not found"
            
            auction = self.nft_system.marketplace_data['auctions'][auction_id]
            
            # Check if auction is still active
            if auction['status'] != 'active':
                return False, "Auction is not active"
            
            if datetime.now(timezone.utc) > datetime.fromisoformat(auction['end_time']):
                auction['status'] = 'expired'
                self.nft_system.save_marketplace_data()
                return False, "Auction has ended"
            
            # Check bid amount
            if bid_amount <= auction['current_bid']:
                return False, f"Bid must be higher than current bid of ${auction['current_bid']:,.2f}"
            
            # Update auction
            auction['current_bid'] = bid_amount
            auction['highest_bidder'] = bidder_id
            auction['bids'].append({
                'bidder_id': bidder_id,
                'amount': bid_amount,
                'timestamp': datetime.now(timezone.utc).isoformat()
            })
            
            self.nft_system.save_marketplace_data()
            return True, "Bid placed successfully"
            
        except Exception as e:
            print(f"Error placing bid: {e}")
            return False, "Error placing bid"

def setup_nft_system(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup NFT system"""
    
    # Initialize systems
    nft_system = NFTSystem(bot, db_ref)
    loot_box_system = LootBoxSystem(nft_system)
    fusion_system = FusionSystem(nft_system)
    marketplace = NFTMarketplace(nft_system)
    
    @bot.tree.command(name="nft_collection", description="View your NFT collection")
    @app_commands.describe(
        user="User to view collection (optional)",
        rarity="Filter by rarity (optional)",
        nft_type="Filter by type (optional)"
    )
    async def nft_collection(interaction: discord.Interaction, user: Optional[discord.Member] = None, rarity: Optional[str] = None, nft_type: Optional[str] = None):
        """View NFT collection"""
        try:
            target_user = user or interaction.user
            user_id = str(target_user.id)
            
            nfts = nft_system.get_user_nfts(user_id)
            
            if not nfts:
                embed = discord.Embed(
                    title=f"📦 {target_user.display_name}'s Collection",
                    description="No NFTs found. Try opening some loot boxes!",
                    color=discord.Color.light_grey()
                )
                await interaction.response.send_message(embed=embed)
                return
            
            # Apply filters
            filtered_nfts = nfts
            if rarity:
                filtered_nfts = [nft for nft in filtered_nfts if nft['rarity'].lower() == rarity.lower()]
            if nft_type:
                filtered_nfts = [nft for nft in filtered_nfts if nft['type'].lower() == nft_type.lower()]
            
            # Create pages of NFTs
            items_per_page = 10
            total_pages = (len(filtered_nfts) + items_per_page - 1) // items_per_page
            
            if total_pages == 0:
                embed = discord.Embed(
                    title=f"📦 {target_user.display_name}'s Collection",
                    description="No NFTs match your filters.",
                    color=discord.Color.light_grey()
                )
                await interaction.response.send_message(embed=embed)
                return
            
            # Show first page
            page = 0
            start_idx = page * items_per_page
            end_idx = min(start_idx + items_per_page, len(filtered_nfts))
            
            embed = discord.Embed(
                title=f"📦 {target_user.display_name}'s Collection",
                description=f"Showing {start_idx + 1}-{end_idx} of {len(filtered_nfts)} NFTs",
                color=discord.Color.blue()
            )
            
            for nft in filtered_nfts[start_idx:end_idx]:
                rarity_enum = NFTRarity[nft['rarity']]
                rarity_info = rarity_enum.value
                
                embed.add_field(
                    name=f"{rarity_info['emoji']} {nft['name']}",
                    value=f"**ID:** `{nft['id'][:8]}...`\n**Rarity:** {rarity_info['name']}\n**Level:** {nft['level']}\n**Type:** {nft['type'].replace('_', ' ').title()}",
                    inline=True
                )
            
            # Count by rarity
            rarity_counts = {}
            for nft in nfts:
                rarity_counts[nft['rarity']] = rarity_counts.get(nft['rarity'], 0) + 1
            
            rarity_text = []
            for rarity in NFTRarity:
                count = rarity_counts.get(rarity.name, 0)
                if count > 0:
                    rarity_text.append(f"{rarity.value['emoji']} {rarity.value['name']}: {count}")
            
            embed.add_field(
                name="📊 Collection Summary",
                value="\n".join(rarity_text) if rarity_text else "No NFTs",
                inline=False
            )
            
            if total_pages > 1:
                embed.set_footer(text=f"Page {page + 1} of {total_pages}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error viewing collection: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="open_lootbox", description="Open a loot box to get NFTs")
    @app_commands.describe(
        box_type="Type of loot box to open",
        quantity="Number of boxes to open (default: 1)"
    )
    @app_commands.choices(box_type=[
        app_commands.Choice(name="Basic Pack (100 coins)", value="basic"),
        app_commands.Choice(name="Premium Pack (50 gems)", value="premium"),
        app_commands.Choice(name="Legendary Pack (200 gems)", value="legendary")
    ])
    async def open_lootbox(interaction: discord.Interaction, box_type: str, quantity: Optional[int] = 1):
        """Open loot boxes"""
        try:
            if quantity < 1 or quantity > 10:
                await interaction.response.send_message("❌ You can only open 1-10 boxes at a time.", ephemeral=True)
                return
            
            user_id = str(interaction.user.id)
            user_data = await get_user_data_func(user_id)
            
            if not user_data:
                await interaction.response.send_message("❌ User data not found.", ephemeral=True)
                return
            
            box_config = loot_box_system.loot_box_types[box_type]
            total_cost = box_config['cost'] * quantity
            currency = box_config['currency']
            
            # Check if user has enough currency
            user_currency = user_data.get(currency, 0)
            if user_currency < total_cost:
                await interaction.response.send_message(
                    f"❌ You need {total_cost:,} {currency} but only have {user_currency:,}.",
                    ephemeral=True
                )
                return
            
            # Deduct cost
            user_data[currency] -= total_cost
            await update_user_data_func(user_id, user_data)
            
            # Open boxes
            all_rewards = []
            for _ in range(quantity):
                rewards = await loot_box_system.open_loot_box(user_id, box_type)
                all_rewards.extend(rewards)
            
            # Create result embed
            embed = discord.Embed(
                title="📦 Loot Box Results",
                description=f"Opened {quantity}x {box_config['name']}",
                color=discord.Color.gold()
            )
            
            # Group by rarity
            rarity_groups = {}
            for nft in all_rewards:
                rarity = nft['rarity']
                if rarity not in rarity_groups:
                    rarity_groups[rarity] = []
                rarity_groups[rarity].append(nft)
            
            for rarity_name, nfts in rarity_groups.items():
                rarity_enum = NFTRarity[rarity_name]
                rarity_info = rarity_enum.value
                
                nft_list = []
                for nft in nfts:
                    nft_list.append(f"• {nft['name']} (Lv.{nft['level']})")
                
                embed.add_field(
                    name=f"{rarity_info['emoji']} {rarity_info['name']} ({len(nfts)})",
                    value="\n".join(nft_list[:5]) + ("..." if len(nft_list) > 5 else ""),
                    inline=True
                )
            
            embed.add_field(
                name="💰 Cost",
                value=f"{total_cost:,} {currency}",
                inline=True
            )
            
            embed.add_field(
                name="🎁 Total Rewards",
                value=f"{len(all_rewards)} NFTs",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error opening loot box: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="fuse_nfts", description="Fuse NFTs together")
    @app_commands.describe(
        nft_ids="Comma-separated NFT IDs to fuse",
        recipe="Fusion recipe to use"
    )
    @app_commands.choices(recipe=[
        app_commands.Choice(name="Rarity Upgrade (3 same rarity → next rarity)", value="rarity_upgrade"),
        app_commands.Choice(name="Level Boost (2 same type → higher level)", value="level_boost")
    ])
    async def fuse_nfts(interaction: discord.Interaction, nft_ids: str, recipe: str):
        """Fuse NFTs"""
        try:
            user_id = str(interaction.user.id)
            user_data = await get_user_data_func(user_id)
            
            if not user_data:
                await interaction.response.send_message("❌ User data not found.", ephemeral=True)
                return
            
            # Parse NFT IDs
            id_list = [nft_id.strip() for nft_id in nft_ids.split(',')]
            
            # Validate fusion
            can_fuse, message = fusion_system.can_fuse(id_list, recipe)
            if not can_fuse:
                await interaction.response.send_message(f"❌ {message}", ephemeral=True)
                return
            
            # Check gem cost
            recipe_config = fusion_system.fusion_recipes[recipe]
            gems_needed = recipe_config['cost']
            user_gems = user_data.get('gems', 0)
            
            if user_gems < gems_needed:
                await interaction.response.send_message(
                    f"❌ You need {gems_needed} gems but only have {user_gems}.",
                    ephemeral=True
                )
                return
            
            # Deduct gems
            user_data['gems'] -= gems_needed
            await update_user_data_func(user_id, user_data)
            
            # Attempt fusion
            success, result_message, result_nft = await fusion_system.fuse_nfts(user_id, id_list, recipe)
            
            embed = discord.Embed(
                title="⚗️ NFT Fusion",
                description=result_message,
                color=discord.Color.green() if success else discord.Color.red()
            )
            
            if success and result_nft:
                rarity_enum = NFTRarity[result_nft['rarity']]
                rarity_info = rarity_enum.value
                
                embed.add_field(
                    name="🎉 Result",
                    value=f"{rarity_info['emoji']} **{result_nft['name']}**\nRarity: {rarity_info['name']}\nLevel: {result_nft['level']}\nID: `{result_nft['id'][:8]}...`",
                    inline=False
                )
            
            embed.add_field(
                name="💎 Cost",
                value=f"{gems_needed} gems",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error fusing NFTs: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="nft_info", description="View detailed NFT information")
    @app_commands.describe(nft_id="NFT ID to view")
    async def nft_info(interaction: discord.Interaction, nft_id: str):
        """View NFT details"""
        try:
            nft, owner_id = nft_system.find_nft(nft_id)
            
            if not nft:
                await interaction.response.send_message("❌ NFT not found.", ephemeral=True)
                return
            
            # Get owner info
            try:
                owner = await bot.fetch_user(int(owner_id))
                owner_name = owner.display_name
            except:
                owner_name = f"User {owner_id}"
            
            rarity_enum = NFTRarity[nft['rarity']]
            rarity_info = rarity_enum.value
            
            embed = discord.Embed(
                title=f"{rarity_info['emoji']} {nft['name']}",
                description=nft['description'],
                color=rarity_info['color']
            )
            
            embed.add_field(name="🆔 ID", value=f"`{nft['id']}`", inline=True)
            embed.add_field(name="✨ Rarity", value=rarity_info['name'], inline=True)
            embed.add_field(name="📈 Level", value=str(nft['level']), inline=True)
            embed.add_field(name="👤 Owner", value=owner_name, inline=True)
            embed.add_field(name="🔧 Type", value=nft['type'].replace('_', ' ').title(), inline=True)
            embed.add_field(name="⚗️ Fusions", value=str(nft['fusion_count']), inline=True)
            
            if nft['properties']:
                properties_text = []
                for key, value in nft['properties'].items():
                    properties_text.append(f"**{key.title()}:** {value}")
                
                embed.add_field(
                    name="🏷️ Properties",
                    value="\n".join(properties_text),
                    inline=False
                )
            
            created_date = datetime.fromisoformat(nft['created_at'])
            embed.set_footer(text=f"Created on {created_date.strftime('%B %d, %Y')}")
            
            if nft.get('image_url'):
                embed.set_thumbnail(url=nft['image_url'])
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error viewing NFT: {str(e)}", ephemeral=True)
    
    return {
        'nft_system': nft_system,
        'loot_box_system': loot_box_system,
        'fusion_system': fusion_system,
        'marketplace': marketplace
    }

