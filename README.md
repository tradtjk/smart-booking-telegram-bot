# Telegram Booking Bot 📅

A professional Telegram bot for online booking/appointment scheduling with admin panel.

## Features

### For Clients
- 🧑 Easy booking flow
- 📅 Select service, date, and time
- ✅ Booking confirmation
- 📬 Status notifications

### For Administrators (Demo Mode)
- 📋 View all bookings
- ⏳ Filter new bookings
- 📊 Statistics dashboard
- 📤 Export to CSV
- ✅/❌ Confirm or cancel bookings

## Tech Stack

- Python 3.10+
- python-telegram-bot v20
- SQLite database
- FSM (Finite State Machine) for conversation flow

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TOKEN` | Telegram Bot Token (from @BotFather) |
| `ADMIN_IDS` | Comma-separated admin Telegram IDs (optional for demo) |

## Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template)

1. Fork this repository
2. Create a new project on [Railway](https://railway.app)
3. Connect your GitHub repository
4. Add environment variables:
   - `TOKEN` - Your bot token from @BotFather
   - `ADMIN_IDS` - (Optional) Your Telegram ID for admin access
5. Deploy!

## Local Development

```bash
# Clone repository
git clone <your-repo-url>
cd booking_bot

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export TOKEN=your_bot_token
export ADMIN_IDS=your_telegram_id

# Run bot
python bot.py
```

## Project Structure

```
booking_bot/
├── bot.py              # Main bot file
├── config.py           # Configuration & messages
├── db.py               # Database operations
├── keyboards.py        # Telegram keyboards
├── states.py           # FSM states
├── requirements.txt    # Dependencies
├── Procfile            # Railway/Heroku process file
├── railway.json        # Railway configuration
└── .gitignore          # Git ignore file
```

## Demo Mode

When `ADMIN_IDS` is not set, anyone can access the admin panel (Demo Mode).
This is useful for showcasing the bot's capabilities.

## License

MIT License - Feel free to use for your projects!

---

Made with ❤️ for portfolio demonstration
