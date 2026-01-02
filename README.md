# Sagar Menu Backend

FastAPI backend for Sagar Cafe digital menu - sends order notifications to Telegram.

## Local Development

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Telegram credentials
   ```

3. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

4. Test the API:
   - API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

## Deploy to Render

1. Push this folder to a GitHub repo
2. Create a new Web Service on Render
3. Connect your GitHub repo
4. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info |
| GET | `/health` | Health check |
| POST | `/webhook/order` | Receive order, send to Telegram |
| GET | `/docs` | Interactive API documentation |

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | Kitchen group chat ID (negative number) |
