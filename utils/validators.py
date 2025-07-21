"""
Input validation utilities for GetAlife Discord Bot
Provides comprehensive validation for user inputs and data sanitization
"""

import re
import logging
from typing import Optional, Union, List, Dict, Any
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)

class InputValidator:
    """Comprehensive input validation class"""
    
    # Stock symbol patterns
    STOCK_SYMBOL_PATTERN = re.compile(r'^[A-Z]{1,5}$')
    
    # Amount patterns
    AMOUNT_PATTERN = re.compile(r'^\d+(\.\d{1,2})?[kmbt]?$', re.IGNORECASE)
    
    # Username patterns (Discord usernames)
    USERNAME_PATTERN = re.compile(r'^[a-zA-Z0-9_]{2,32}$')
    
    # Common dangerous patterns to filter
    DANGEROUS_PATTERNS = [
        re.compile(r'<script.*?>', re.IGNORECASE),
        re.compile(r'javascript:', re.IGNORECASE),
        re.compile(r'on\w+\s*=', re.IGNORECASE),
        re.compile(r'<iframe.*?>', re.IGNORECASE),
        re.compile(r'<object.*?>', re.IGNORECASE),
        re.compile(r'<embed.*?>', re.IGNORECASE),
    ]
    
    @classmethod
    def validate_amount(cls, amount_str: str, min_amount: float = 0, max_amount: float = None) -> Optional[float]:
        """
        Validate and parse amount string with k, m, b, t suffixes
        
        Args:
            amount_str: String representation of amount
            min_amount: Minimum allowed amount
            max_amount: Maximum allowed amount (None for no limit)
            
        Returns:
            Parsed amount as float or None if invalid
        """
        if not amount_str or not isinstance(amount_str, str):
            return None
        
        amount_str = amount_str.strip().lower()
        
        # Remove $ symbol if present
        amount_str = amount_str.replace('$', '').replace(',', '')
        
        if not amount_str:
            return None
        
        # Check basic pattern
        if not cls.AMOUNT_PATTERN.match(amount_str):
            return None
        
        try:
            # Handle suffixes
            multipliers = {
                'k': 1_000,
                'm': 1_000_000,
                'b': 1_000_000_000,
                't': 1_000_000_000_000
            }
            
            multiplier = 1
            if amount_str[-1] in multipliers:
                multiplier = multipliers[amount_str[-1]]
                amount_str = amount_str[:-1]
            
            # Parse the number
            amount = float(amount_str) * multiplier
            
            # Validate range
            if amount < min_amount:
                return None
            
            if max_amount is not None and amount > max_amount:
                return None
            
            return amount
            
        except (ValueError, TypeError):
            return None
    
    @classmethod
    def validate_stock_symbol(cls, symbol: str) -> Optional[str]:
        """
        Validate stock symbol format
        
        Args:
            symbol: Stock symbol string
            
        Returns:
            Normalized symbol or None if invalid
        """
        if not symbol or not isinstance(symbol, str):
            return None
        
        symbol = symbol.strip().upper()
        
        if not cls.STOCK_SYMBOL_PATTERN.match(symbol):
            return None
        
        return symbol
    
    @classmethod
    def validate_user_id(cls, user_id: Union[str, int]) -> Optional[int]:
        """
        Validate Discord user ID
        
        Args:
            user_id: User ID as string or int
            
        Returns:
            User ID as int or None if invalid
        """
        try:
            user_id = int(user_id)
            # Discord user IDs are 64-bit integers
            if 0 < user_id < 2**64:
                return user_id
        except (ValueError, TypeError):
            pass
        
        return None
    
    @classmethod
    def validate_percentage(cls, percentage_str: str, min_pct: float = 0, max_pct: float = 100) -> Optional[float]:
        """
        Validate percentage input
        
        Args:
            percentage_str: Percentage as string (with or without % symbol)
            min_pct: Minimum allowed percentage
            max_pct: Maximum allowed percentage
            
        Returns:
            Percentage as float or None if invalid
        """
        if not percentage_str or not isinstance(percentage_str, str):
            return None
        
        percentage_str = percentage_str.strip().replace('%', '')
        
        try:
            percentage = float(percentage_str)
            if min_pct <= percentage <= max_pct:
                return percentage
        except (ValueError, TypeError):
            pass
        
        return None
    
    @classmethod
    def validate_duration_days(cls, duration_str: str, min_days: int = 1, max_days: int = 365) -> Optional[int]:
        """
        Validate duration in days
        
        Args:
            duration_str: Duration as string
            min_days: Minimum allowed days
            max_days: Maximum allowed days
            
        Returns:
            Duration as int or None if invalid
        """
        if not duration_str or not isinstance(duration_str, str):
            return None
        
        try:
            days = int(duration_str.strip())
            if min_days <= days <= max_days:
                return days
        except (ValueError, TypeError):
            pass
        
        return None
    
    @classmethod
    def sanitize_text_input(cls, text: str, max_length: int = 1000, allow_mentions: bool = False) -> str:
        """
        Sanitize text input to prevent injection attacks
        
        Args:
            text: Input text to sanitize
            max_length: Maximum allowed length
            allow_mentions: Whether to allow Discord mentions
            
        Returns:
            Sanitized text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Remove dangerous patterns
        for pattern in cls.DANGEROUS_PATTERNS:
            text = pattern.sub('', text)
        
        # Remove mentions if not allowed
        if not allow_mentions:
            text = re.sub(r'<@[!&]?\d+>', '', text)  # User/role mentions
            text = re.sub(r'<#\d+>', '', text)       # Channel mentions
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Truncate to max length
        if len(text) > max_length:
            text = text[:max_length-3] + "..."
        
        return text
    
    @classmethod
    def validate_command_args(cls, args: List[str], expected_count: int, 
                            min_count: int = None) -> bool:
        """
        Validate command arguments count
        
        Args:
            args: List of command arguments
            expected_count: Expected number of arguments
            min_count: Minimum required arguments (defaults to expected_count)
            
        Returns:
            True if valid, False otherwise
        """
        if min_count is None:
            min_count = expected_count
        
        return min_count <= len(args) <= expected_count
    
    @classmethod
    def validate_bet_amount(cls, amount_str: str, user_balance: float, 
                          min_bet: float = 5.0) -> Optional[float]:
        """
        Validate betting amount against user balance
        
        Args:
            amount_str: Bet amount as string
            user_balance: User's current balance
            min_bet: Minimum bet amount
            
        Returns:
            Validated bet amount or None if invalid
        """
        bet_amount = cls.validate_amount(amount_str, min_amount=min_bet)
        
        if bet_amount is None:
            return None
        
        if bet_amount > user_balance:
            return None
        
        return bet_amount
    
    @classmethod
    def validate_investment_data(cls, symbol: str, amount_str: str, 
                               user_balance: float) -> Dict[str, Any]:
        """
        Validate investment data (symbol and amount)
        
        Args:
            symbol: Stock symbol
            amount_str: Investment amount as string
            user_balance: User's current balance
            
        Returns:
            Dictionary with validation results
        """
        result = {
            'valid': False,
            'symbol': None,
            'amount': None,
            'errors': []
        }
        
        # Validate symbol
        validated_symbol = cls.validate_stock_symbol(symbol)
        if validated_symbol is None:
            result['errors'].append("Invalid stock symbol format")
        else:
            result['symbol'] = validated_symbol
        
        # Validate amount
        validated_amount = cls.validate_amount(amount_str, min_amount=1.0)
        if validated_amount is None:
            result['errors'].append("Invalid investment amount")
        elif validated_amount > user_balance:
            result['errors'].append("Insufficient funds")
        else:
            result['amount'] = validated_amount
        
        result['valid'] = len(result['errors']) == 0
        return result
    
    @classmethod
    def validate_fd_data(cls, amount_str: str, duration_str: str, 
                        user_balance: float) -> Dict[str, Any]:
        """
        Validate Fixed Deposit data
        
        Args:
            amount_str: FD amount as string
            duration_str: FD duration as string
            user_balance: User's current balance
            
        Returns:
            Dictionary with validation results
        """
        result = {
            'valid': False,
            'amount': None,
            'duration': None,
            'errors': []
        }
        
        # Validate amount
        validated_amount = cls.validate_amount(amount_str, min_amount=100.0)
        if validated_amount is None:
            result['errors'].append("Invalid FD amount (minimum $100)")
        elif validated_amount > user_balance:
            result['errors'].append("Insufficient funds")
        else:
            result['amount'] = validated_amount
        
        # Validate duration
        validated_duration = cls.validate_duration_days(duration_str, min_days=7, max_days=365)
        if validated_duration is None:
            result['errors'].append("Invalid duration (7-365 days)")
        else:
            result['duration'] = validated_duration
        
        result['valid'] = len(result['errors']) == 0
        return result
    
    @classmethod
    def validate_transfer_data(cls, amount_str: str, target_user_id: str,
                             sender_balance: float) -> Dict[str, Any]:
        """
        Validate money transfer data
        
        Args:
            amount_str: Transfer amount as string
            target_user_id: Target user ID as string
            sender_balance: Sender's current balance
            
        Returns:
            Dictionary with validation results
        """
        result = {
            'valid': False,
            'amount': None,
            'target_user_id': None,
            'errors': []
        }
        
        # Validate amount
        validated_amount = cls.validate_amount(amount_str, min_amount=1.0)
        if validated_amount is None:
            result['errors'].append("Invalid transfer amount")
        elif validated_amount > sender_balance:
            result['errors'].append("Insufficient funds")
        else:
            result['amount'] = validated_amount
        
        # Validate target user ID
        validated_user_id = cls.validate_user_id(target_user_id)
        if validated_user_id is None:
            result['errors'].append("Invalid user ID")
        else:
            result['target_user_id'] = validated_user_id
        
        result['valid'] = len(result['errors']) == 0
        return result

# Convenience functions for common validations
def validate_amount(amount_str: str, min_amount: float = 0, max_amount: float = None) -> Optional[float]:
    """Convenience function for amount validation"""
    return InputValidator.validate_amount(amount_str, min_amount, max_amount)

def validate_stock_symbol(symbol: str) -> Optional[str]:
    """Convenience function for stock symbol validation"""
    return InputValidator.validate_stock_symbol(symbol)

def sanitize_input(text: str, max_length: int = 1000) -> str:
    """Convenience function for input sanitization"""
    return InputValidator.sanitize_text_input(text, max_length)

def validate_bet(amount_str: str, user_balance: float, min_bet: float = 5.0) -> Optional[float]:
    """Convenience function for bet validation"""
    return InputValidator.validate_bet_amount(amount_str, user_balance, min_bet)