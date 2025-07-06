"""
Timezone Fix Utility for GetAlife Bot
Fixes all timezone-aware and timezone-naive datetime mixing issues
"""

from datetime import datetime, timezone, timedelta
import re

def get_utc_now():
    """Get current UTC time as timezone-naive datetime for compatibility"""
    return datetime.utcnow()

def parse_datetime_safe(datetime_str):
    """Safely parse datetime string, handling both timezone-aware and naive formats"""
    if not datetime_str:
        return None
    
    try:
        # Try parsing as ISO format first
        dt = datetime.fromisoformat(datetime_str)
        
        # If it has timezone info, convert to UTC and make naive
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        
        return dt
    except Exception:
        # Fallback to current time if parsing fails
        return get_utc_now()

def datetime_to_iso(dt):
    """Convert datetime to ISO string format"""
    if dt is None:
        return None
    
    # Ensure it's timezone-naive UTC
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    
    return dt.isoformat()

def calculate_time_difference(start_time, end_time=None):
    """Calculate time difference safely"""
    if end_time is None:
        end_time = get_utc_now()
    
    # Ensure both are timezone-naive
    if isinstance(start_time, str):
        start_time = parse_datetime_safe(start_time)
    if isinstance(end_time, str):
        end_time = parse_datetime_safe(end_time)
    
    if start_time is None or end_time is None:
        return timedelta(0)
    
    # Make sure both are timezone-naive
    if start_time.tzinfo is not None:
        start_time = start_time.astimezone(timezone.utc).replace(tzinfo=None)
    if end_time.tzinfo is not None:
        end_time = end_time.astimezone(timezone.utc).replace(tzinfo=None)
    
    return end_time - start_time
