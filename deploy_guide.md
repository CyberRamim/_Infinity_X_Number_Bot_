# 🚀 Deployment Guide

## 1. Prerequisites
- GitHub Account
- Render Account
- MongoDB Atlas Account
- Telegram Bot Token

## 2. Environment Variables
Add these in Render:
- `BOT_TOKEN`
- `OWNER_ID`
- `MONGO_URI`
- `VOLTX_TOKEN`
- `IVSMS_URL`

## 3. Deploy Steps
1. Push code to GitHub
2. Go to render.com
3. New → Web Service
4. Connect GitHub repo
5. Add Environment Variables
6. Deploy

## 4. Keep Bot Online
- Use UptimeRobot.com
- Ping every 5 minutes

## 5. Test
- Send `/start` to bot
- Check admin panel: `/admin`
