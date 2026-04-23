# XAU/USD Signal Tool — Deployment Guide

## Deploy FREE on Render.com (10 minutes)

### Step 1 — Get a free Alpha Vantage API key (2 min)
1. Go to https://www.alphavantage.co/support/#api-key
2. Fill in your email and click "GET FREE API KEY"
3. Copy your key (looks like: ABCDEF123456)

### Step 2 — Upload to GitHub (3 min)
1. Go to https://github.com and create a free account if you don't have one
2. Click "+" → "New repository" → name it "xauusd-signals" → click "Create repository"
3. Click "uploading an existing file" link
4. Drag and drop ALL files from this folder into the upload area
5. Click "Commit changes"

### Step 3 — Deploy on Render (5 min)
1. Go to https://render.com and sign up free (use GitHub login)
2. Click "New +" → "Web Service"
3. Click "Connect" next to your "xauusd-signals" repository
4. Fill in:
   - Name: xauusd-signal-tool
   - Environment: Python 3
   - Build Command: pip install -r requirements.txt
   - Start Command: gunicorn app:app
5. Scroll down to "Environment Variables" → Add:
   - Key: ALPHA_KEY
   - Value: (paste your Alpha Vantage key)
6. Click "Create Web Service"
7. Wait 2-3 minutes for build
8. Your URL will be: https://xauusd-signal-tool.onrender.com

## Features
- Live XAU/USD price from Alpha Vantage API
- M5 / M15 / H1 signal switching
- Auto-refresh every 60 seconds
- Entry, SL, TP levels calculated from live price
- Position sizing for $100 account
- Dark theme optimized for trading

## Important Notes
- Free Render tier sleeps after 15 min inactivity (takes ~30s to wake)
- Alpha Vantage free key = 25 API calls/day (one per refresh)
- This is analysis only, NOT financial advice
- Always verify on your MT5 before trading
