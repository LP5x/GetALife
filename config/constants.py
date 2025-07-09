"""
Configuration constants for GetAlife Discord Bot
"""

# API URLs
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"
FIREBASE_DATABASE_URL = "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"

# Admin Configuration
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

# Database Configuration
MAX_TRANSACTION_HISTORY = 50
MAX_AUDIT_LOG_ENTRIES = 100
CACHE_TTL = 300  # 5 minutes

# Gaming Configuration
MAX_BET_AMOUNT = 1000000  # 1M
MIN_BET_AMOUNT = 10
DEFAULT_COOLDOWN = 60  # seconds

# Lootbox Configuration
LOOTBOX_TIERS = {
    'starter': {
        'name': 'Starter Box',
        'emoji': '📦',
        'wallet_cost': 250,
        'gem_cost': 0,
        'nft_chance': 0.15,
        'gem_min': 2, 'gem_max': 8,
        'coin_min': 100, 'coin_max': 400,
        'rarity': 'Common'
    },
    'bronze': {
        'name': 'Bronze Box',
        'emoji': '🟫',
        'wallet_cost': 500,
        'gem_cost': 15,
        'nft_chance': 0.3,
        'gem_min': 5, 'gem_max': 15,
        'coin_min': 200, 'coin_max': 800,
        'rarity': 'Common'
    },
    'silver': {
        'name': 'Silver Box',
        'emoji': '⚪',
        'wallet_cost': 2000,
        'gem_cost': 50,
        'nft_chance': 0.5,
        'gem_min': 15, 'gem_max': 35,
        'coin_min': 800, 'coin_max': 2500,
        'rarity': 'Uncommon'
    },
    'gold': {
        'name': 'Gold Box',
        'emoji': '🟡',
        'wallet_cost': 5000,
        'gem_cost': 120,
        'nft_chance': 0.7,
        'gem_min': 35, 'gem_max': 75,
        'coin_min': 2000, 'coin_max': 8000,
        'rarity': 'Rare'
    },
    'platinum': {
        'name': 'Platinum Box',
        'emoji': '🔘',
        'wallet_cost': 12000,
        'gem_cost': 250,
        'nft_chance': 0.85,
        'gem_min': 75, 'gem_max': 150,
        'coin_min': 5000, 'coin_max': 15000,
        'rarity': 'Epic'
    },
    'diamond': {
        'name': 'Diamond Box',
        'emoji': '💎',
        'wallet_cost': 25000,
        'gem_cost': 500,
        'nft_chance': 0.95,
        'gem_min': 150, 'gem_max': 300,
        'coin_min': 10000, 'coin_max': 30000,
        'rarity': 'Legendary'
    },
    'mythic': {
        'name': 'Mythic Box',
        'emoji': '🌟',
        'wallet_cost': 50000,
        'gem_cost': 1000,
        'nft_chance': 0.99,
        'gem_min': 300, 'gem_max': 600,
        'coin_min': 25000, 'coin_max': 75000,
        'rarity': 'Mythic'
    }
}

# Time Constants
SECONDS_PER_DAY = 86400
SECONDS_PER_HOUR = 3600
SECONDS_PER_MINUTE = 60

# Embed Colors
COLORS = {
    'SUCCESS': 0x00FF00,
    'ERROR': 0xFF0000,
    'WARNING': 0xFFFF00,
    'INFO': 0x0080FF,
    'GOLD': 0xFFD700,
    'PURPLE': 0x800080
}

# Rate Limits
RATE_LIMIT_COMMANDS = {
    'salary': 24 * 3600,  # 24 hours
    'daily_gems': 24 * 3600,  # 24 hours
    'casino_games': 5,  # 5 seconds
    'stock_trade': 10,  # 10 seconds
}

# Stock Market Configuration
DIVIDEND_STOCKS = {
    'AAPL': 0.0025,
    'MSFT': 0.002,
    'JNJ': 0.003,
    'KO': 0.0035,
    'PG': 0.003
}

# Achievement Thresholds
ACHIEVEMENT_THRESHOLDS = {
    'first_investment': 1,
    'net_worth_10k': 10000,
    'net_worth_100k': 100000,
    'net_worth_1m': 1000000,
    'salary_streak_7': 7,
    'salary_streak_30': 30,
    'salary_streak_100': 100
}

# NFT Rarities
NFT_RARITIES = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary', 'Mythic']

# Multipliers for amount parsing
AMOUNT_MULTIPLIERS = {
    'k': 1_000,
    'm': 1_000_000,
    'b': 1_000_000_000,
    't': 1_000_000_000_000
}
