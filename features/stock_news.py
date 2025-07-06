"""
Stock News and Sentiment Analysis Module for GetAlife Bot
Provides stock news, sentiment analysis, and market insights
"""

import aiohttp
import discord
from discord.ext import commands
from discord import app_commands
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
import re

class StockNewsFeatures:
    def __init__(self, bot):
        self.bot = bot
        self.finnhub_api_key = os.getenv("FINNHUB_API_KEY")
        self.news_api_key = os.getenv("NEWS_API_KEY")  # Get from NewsAPI.org
    
    async def fetch_stock_news(self, symbol: str, limit: int = 5) -> List[Dict]:
        """Fetch recent news for a stock symbol using Finnhub"""
        try:
            # Calculate date range (last 7 days)
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=7)
            
            url = f"https://finnhub.io/api/v1/company-news"
            params = {
                "symbol": symbol.upper(),
                "from": start_date.strftime("%Y-%m-%d"),
                "to": end_date.strftime("%Y-%m-%d"),
                "token": self.finnhub_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        news_data = await response.json()
                        # Filter and limit results
                        filtered_news = []
                        for article in news_data[:limit]:
                            if article.get('headline') and article.get('url'):
                                filtered_news.append({
                                    'headline': article['headline'][:100] + "..." if len(article['headline']) > 100 else article['headline'],
                                    'summary': article.get('summary', 'No summary available')[:200] + "..." if article.get('summary') and len(article.get('summary', '')) > 200 else article.get('summary', 'No summary available'),
                                    'url': article['url'],
                                    'source': article.get('source', 'Unknown'),
                                    'datetime': article.get('datetime', 0)
                                })
                        return filtered_news
        except Exception as e:
            print(f"Error fetching news for {symbol}: {e}")
        return []
    
    async def analyze_sentiment(self, symbol: str) -> Dict:
        """Analyze sentiment for a stock using Finnhub sentiment data"""
        try:
            url = f"https://finnhub.io/api/v1/news-sentiment"
            params = {
                "symbol": symbol.upper(),
                "token": self.finnhub_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        sentiment_data = await response.json()
                        
                        # Extract sentiment metrics
                        buzz = sentiment_data.get('buzz', {})
                        sentiment = sentiment_data.get('sentiment', {})
                        
                        # Calculate overall sentiment score
                        pos_score = sentiment.get('bullishPercent', 0)
                        neg_score = sentiment.get('bearishPercent', 0)
                        
                        if pos_score > neg_score + 10:
                            overall = "🟢 Bullish"
                        elif neg_score > pos_score + 10:
                            overall = "🔴 Bearish"
                        else:
                            overall = "🟡 Neutral"
                        
                        return {
                            'overall': overall,
                            'bullish_percent': pos_score,
                            'bearish_percent': neg_score,
                            'articles_in_last_week': buzz.get('articlesInLastWeek', 0),
                            'buzz': buzz.get('buzz', 0),
                            'weekly_average': buzz.get('weeklyAverage', 0)
                        }
        except Exception as e:
            print(f"Error analyzing sentiment for {symbol}: {e}")
        
        return {
            'overall': "🟡 Neutral",
            'bullish_percent': 50,
            'bearish_percent': 50,
            'articles_in_last_week': 0,
            'buzz': 0,
            'weekly_average': 0
        }

def setup_stock_news_commands(bot):
    """Setup stock news and sentiment commands"""
    news_features = StockNewsFeatures(bot)
    
    @bot.tree.command(name="stock_news", description="Get recent news about a stock")
    @app_commands.describe(symbol="Stock symbol (e.g., AAPL, TSLA)")
    async def stock_news(interaction: discord.Interaction, symbol: str):
        """Fetch and display recent stock news"""
        await interaction.response.defer()
        
        try:
            symbol = symbol.upper().strip()
            news_articles = await news_features.fetch_stock_news(symbol, limit=5)
            
            if not news_articles:
                embed = discord.Embed(
                    title=f"📰 No Recent News for {symbol}",
                    description="No recent news articles found for this stock symbol.",
                    color=discord.Color.orange()
                )
                await interaction.followup.send(embed=embed)
                return
            
            embed = discord.Embed(
                title=f"📰 Recent News for {symbol}",
                description=f"Latest {len(news_articles)} news articles from the past week",
                color=discord.Color.blue()
            )
            
            for i, article in enumerate(news_articles, 1):
                # Format timestamp
                if article['datetime']:
                    timestamp = datetime.fromtimestamp(article['datetime'])
                    time_str = timestamp.strftime("%b %d, %Y")
                else:
                    time_str = "Unknown date"
                
                embed.add_field(
                    name=f"📰 {i}. {article['headline']}",
                    value=(
                        f"**Source:** {article['source']}\n"
                        f"**Date:** {time_str}\n"
                        f"**Summary:** {article['summary']}\n"
                        f"[Read Full Article]({article['url']})"
                    ),
                    inline=False
                )
            
            embed.set_footer(text="News data provided by Finnhub • Click links to read full articles")
            embed.timestamp = datetime.utcnow()
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            await interaction.followup.send("❌ An error occurred while fetching news. Please try again.")
    
    @bot.tree.command(name="predict", description="Get sentiment analysis and prediction for a stock")
    @app_commands.describe(symbol="Stock symbol (e.g., AAPL, GOOGL)")
    async def predict_stock(interaction: discord.Interaction, symbol: str):
        """Analyze sentiment and provide stock prediction"""
        await interaction.response.defer()
        
        try:
            symbol = symbol.upper().strip()
            
            # Get current stock price
            price_url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={news_features.finnhub_api_key}'
            async with aiohttp.ClientSession() as session:
                async with session.get(price_url) as resp:
                    if resp.status != 200:
                        await interaction.followup.send("❌ Invalid stock symbol or API error.")
                        return
                    
                    price_data = await resp.json()
                    current_price = price_data.get('c')
                    prev_close = price_data.get('pc')
                    change = price_data.get('d', 0)
                    change_percent = price_data.get('dp', 0)
                    
                    if not current_price:
                        await interaction.followup.send("❌ Unable to fetch stock data.")
                        return
            
            # Get sentiment analysis
            sentiment = await news_features.analyze_sentiment(symbol)
            
            # Create prediction embed
            embed = discord.Embed(
                title=f"🔮 Stock Prediction: {symbol}",
                description=f"Sentiment analysis and market prediction",
                color=discord.Color.green() if sentiment['overall'].startswith('🟢') else 
                      discord.Color.red() if sentiment['overall'].startswith('🔴') else discord.Color.gold()
            )
            
            # Current price info
            price_emoji = "📈" if change >= 0 else "📉"
            embed.add_field(
                name="💰 Current Market Data",
                value=(
                    f"**Price:** ${current_price:.2f}\n"
                    f"**Change:** ${change:+.2f} ({change_percent:+.2f}%) {price_emoji}\n"
                    f"**Previous Close:** ${prev_close:.2f}"
                ),
                inline=True
            )
            
            # Sentiment analysis
            embed.add_field(
                name="🎯 Sentiment Analysis",
                value=(
                    f"**Overall:** {sentiment['overall']}\n"
                    f"**Bullish:** {sentiment['bullish_percent']:.1f}%\n"
                    f"**Bearish:** {sentiment['bearish_percent']:.1f}%\n"
                    f"**Articles (7d):** {sentiment['articles_in_last_week']}"
                ),
                inline=True
            )
            
            # Prediction logic based on sentiment and price action
            prediction_score = sentiment['bullish_percent'] - sentiment['bearish_percent']
            if change_percent > 0:
                prediction_score += 10
            elif change_percent < -2:
                prediction_score -= 10
            
            if prediction_score > 20:
                prediction = "🚀 Strong Buy - High bullish sentiment"
                confidence = min(85, 60 + abs(prediction_score) // 2)
            elif prediction_score > 5:
                prediction = "📈 Buy - Positive sentiment"
                confidence = min(75, 55 + abs(prediction_score) // 3)
            elif prediction_score > -5:
                prediction = "⚖️ Hold - Mixed sentiment"
                confidence = 50
            elif prediction_score > -20:
                prediction = "📉 Sell - Negative sentiment"
                confidence = min(75, 55 + abs(prediction_score) // 3)
            else:
                prediction = "🔻 Strong Sell - High bearish sentiment"
                confidence = min(85, 60 + abs(prediction_score) // 2)
            
            embed.add_field(
                name="🔮 AI Prediction",
                value=(
                    f"**Signal:** {prediction}\n"
                    f"**Confidence:** {confidence}%\n"
                    f"**Score:** {prediction_score:+.1f}\n"
                    f"**Timeframe:** 1-7 days"
                ),
                inline=False
            )
            
            # Add disclaimer
            embed.add_field(
                name="⚠️ Disclaimer",
                value="This prediction is based on sentiment analysis and should not be considered financial advice. Always do your own research before investing.",
                inline=False
            )
            
            embed.set_footer(text="Powered by Finnhub API • Sentiment data from news analysis")
            embed.timestamp = datetime.utcnow()
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            print(f"Error in predict command: {e}")
            await interaction.followup.send("❌ An error occurred while analyzing the stock. Please try again.")
    
    @bot.command(name="stock_news")
    async def stock_news_prefix(ctx, symbol: str = None):
        """Prefix version of stock news command"""
        if not symbol:
            await ctx.send("❌ Usage: `!stock_news <symbol>`\nExample: `!stock_news AAPL`")
            return
        
        try:
            symbol = symbol.upper().strip()
            news_articles = await news_features.fetch_stock_news(symbol, limit=3)
            
            if not news_articles:
                await ctx.send(f"📰 No recent news found for {symbol}")
                return
            
            embed = discord.Embed(
                title=f"📰 Recent News for {symbol}",
                description=f"Latest {len(news_articles)} news articles",
                color=discord.Color.blue()
            )
            
            for i, article in enumerate(news_articles, 1):
                if article['datetime']:
                    timestamp = datetime.fromtimestamp(article['datetime'])
                    time_str = timestamp.strftime("%b %d")
                else:
                    time_str = "Recent"
                
                embed.add_field(
                    name=f"{i}. {article['headline']}",
                    value=f"**{article['source']}** • {time_str}\n[Read More]({article['url']})",
                    inline=False
                )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error fetching news. Please try again.")
    
    @bot.command(name="predict")
    async def predict_prefix(ctx, symbol: str = None):
        """Prefix version of predict command"""
        if not symbol:
            await ctx.send("❌ Usage: `!predict <symbol>`\nExample: `!predict TSLA`")
            return
        
        try:
            symbol = symbol.upper().strip()
            sentiment = await news_features.analyze_sentiment(symbol)
            
            embed = discord.Embed(
                title=f"🔮 Prediction for {symbol}",
                description=f"**Overall Sentiment:** {sentiment['overall']}",
                color=discord.Color.green() if sentiment['overall'].startswith('🟢') else 
                      discord.Color.red() if sentiment['overall'].startswith('🔴') else discord.Color.gold()
            )
            
            embed.add_field(
                name="📊 Sentiment Breakdown",
                value=(
                    f"**Bullish:** {sentiment['bullish_percent']:.1f}%\n"
                    f"**Bearish:** {sentiment['bearish_percent']:.1f}%\n"
                    f"**News Articles:** {sentiment['articles_in_last_week']}"
                ),
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error analyzing sentiment. Please try again.")

    return news_features
