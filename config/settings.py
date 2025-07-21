"""
Configuration settings for GetAlife Discord Bot
Contains all constants and configuration values
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bot Information
BOT_VERSION = "3.1"
BOT_OWNER = "LP5x"
BOT_LEAD_DEVELOPER = "Itz-Affan"

# Admin Configuration
ADMIN_ID = "727786733500104715"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

# Environment Variables
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

# API Configuration
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"

# Database Configuration
FIREBASE_DATABASE_URL = "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"
FIREBASE_CREDENTIALS_FILE = "firebaseshit.json"

# File Paths
DATA_DIR = 'data'
DATA_FILE = os.path.join(DATA_DIR, 'users_data.json')
TRACKED_STOCKS_FILE = os.path.join('data', 'tracked_stocks.json')

# Bot Configuration
MAX_TRANSACTION_HISTORY = 50
COMMAND_PREFIX = '!'

# Colors for embeds
COLORS = {
    'SUCCESS': 0x00FF00,
    'ERROR': 0xFF0000,
    'WARNING': 0xFFFF00,
    'INFO': 0x0080FF,
}

# Rate Limiting
RATE_LIMIT_COMMANDS = {
    'salary': 86400,  # 24 hours
    'daily_gems': 86400  # 24 hours
}

# Lootbox Configuration
LOOTBOX_TIERS = {
    'starter': {'name': 'Starter Box', 'wallet_cost': 250, 'coin_min': 100, 'coin_max': 400},
    'bronze': {'name': 'Bronze Box', 'wallet_cost': 500, 'coin_min': 200, 'coin_max': 800},
    'silver': {'name': 'Silver Box', 'wallet_cost': 2000, 'coin_min': 800, 'coin_max': 2500},
    'gold': {'name': 'Gold Box', 'wallet_cost': 5000, 'coin_min': 2000, 'coin_max': 8000},
    'platinum': {'name': 'Platinum Box', 'wallet_cost': 12000, 'coin_min': 5000, 'coin_max': 15000},
    'diamond': {'name': 'Diamond Box', 'wallet_cost': 25000, 'coin_min': 10000, 'coin_max': 30000},
    'mythic': {'name': 'Mythic Box', 'wallet_cost': 50000, 'coin_min': 25000, 'coin_max': 75000}
}

# Enhanced Lootbox Configuration
LOOTBOX_CONFIG = {
    'starter': {
        'name': 'Starter Box',
        'wallet_cost': 250,
        'coin_min': 100,
        'coin_max': 400,
        'gem_chance': 0.1,
        'gem_min': 1,
        'gem_max': 3
    },
    'bronze': {
        'name': 'Bronze Box',
        'wallet_cost': 500,
        'coin_min': 200,
        'coin_max': 800,
        'gem_chance': 0.15,
        'gem_min': 2,
        'gem_max': 5
    },
    'silver': {
        'name': 'Silver Box',
        'wallet_cost': 2000,
        'coin_min': 800,
        'coin_max': 2500,
        'gem_chance': 0.25,
        'gem_min': 3,
        'gem_max': 8
    },
    'gold': {
        'name': 'Gold Box',
        'wallet_cost': 5000,
        'coin_min': 2000,
        'coin_max': 8000,
        'gem_chance': 0.35,
        'gem_min': 5,
        'gem_max': 12
    },
    'platinum': {
        'name': 'Platinum Box',
        'wallet_cost': 12000,
        'coin_min': 5000,
        'coin_max': 15000,
        'gem_chance': 0.45,
        'gem_min': 8,
        'gem_max': 20
    },
    'diamond': {
        'name': 'Diamond Box',
        'wallet_cost': 25000,
        'coin_min': 10000,
        'coin_max': 30000,
        'gem_chance': 0.6,
        'gem_min': 15,
        'gem_max': 35
    },
    'mythic': {
        'name': 'Mythic Box',
        'wallet_cost': 50000,
        'coin_min': 25000,
        'coin_max': 75000,
        'gem_chance': 0.8,
        'gem_min': 25,
        'gem_max': 60
    }
}

# Careers System
CAREERS_DATA = {
    "trader": {
        "name": "📈 Stock Trader",
        "description": "Analyze markets and make profitable trades",
        "base_salary": 2000,
        "requirements": {"level": 5, "trading_experience": 10},
        "bonuses": {"successful_trades": 100}
    },
    "developer": {
        "name": "💻 Software Developer",
        "description": "Build applications and solve technical problems",
        "base_salary": 2500,
        "requirements": {"level": 8, "coding_challenges": 5},
        "bonuses": {"projects_completed": 200}
    },
    "entrepreneur": {
        "name": "🚀 Entrepreneur",
        "description": "Start and manage your own business ventures",
        "base_salary": 1500,
        "requirements": {"level": 10, "business_knowledge": 15},
        "bonuses": {"successful_ventures": 500}
    }
}

# NFT System Configuration
NFT_RARITIES = {
    "Common": {"color": 0x808080, "emoji": "🔸", "base_value": 100},
    "Uncommon": {"color": 0x00ff00, "emoji": "🔹", "base_value": 500},
    "Rare": {"color": 0x0080ff, "emoji": "🔷", "base_value": 1500},
    "Epic": {"color": 0x8000ff, "emoji": "🔶", "base_value": 5000},
    "Legendary": {"color": 0xffd700, "emoji": "💎", "base_value": 15000},
    "Mythic": {"color": 0xff0080, "emoji": "⭐", "base_value": 50000}
}

NFT_COLLECTIONS = {
    "CryptoAnimals": ["Lion", "Tiger", "Dragon", "Phoenix", "Unicorn"],
    "DigitalArt": ["Abstract", "Portrait", "Landscape", "Sculpture", "Mosaic"],
    "GameItems": ["Sword", "Shield", "Potion", "Armor", "Ring"],
    "VirtualReal Estate": ["Mansion", "Apartment", "Office", "Shop", "Warehouse"]
}

# Cache Configuration
CACHE_TTL = 300  # 5 minutes default TTL

# Discord Bot Configuration
DISCORD_INTENTS = {
    'message_content': True,
    'members': True,
    'guilds': True
}