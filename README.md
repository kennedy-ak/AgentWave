# AgentWave

AI-powered WhatsApp customer service and sales platform.

## Project Structure

```
AgentWave/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── models/   # SQLAlchemy models
│   │   ├── services/ # Business logic (AI, WhatsApp, RAG)
│   │   ├── core/     # Configuration & security
│   │   └── schemas/  # Pydantic schemas
│   ├── main.py       # Entry point
│   └── requirements.txt
│
└── frontend/          # Next.js frontend
    ├── src/
    │   ├── app/      # Next.js app router pages
    │   ├── components/ # React components
    │   ├── hooks/    # Custom React hooks
    │   ├── lib/      # Utilities
    │   └── types/    # TypeScript types
    └── package.json
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL database
- WhatsApp Business API credentials
- Claude API key
- Pinecone account (optional, for RAG)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys

# Run database migrations (development)
python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"

# Start server
python main.py
```

### Frontend Setup

```bash
cd frontend
npm install

# Copy and configure environment
cp .env.local.example .env.local
# Edit .env.local if needed (defaults are fine for local dev)

# Start dev server
npm run dev
```

### Create First User

```bash
# Via API (or register endpoint)
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "your-password",
    "name": "Admin User",
    "role": "admin"
  }'
```

## Development

### Running Tests

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### WhatsApp Webhook Setup

1. Start ngrok: `ngrok http 8000`
2. Copy the HTTPS URL
3. Update Meta for Developers dashboard:
   - Webhook URL: `https://your-ngrok-url.ngrok.io/api/webhooks/whatsapp`
   - Verify Token: `agentwave_verify_2024`

## API Documentation

Once running, visit:
- Backend API: http://localhost:8000/docs
- Frontend: http://localhost:3000

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, asyncpg
- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS
- **AI**: Claude API (Anthropic)
- **Database**: PostgreSQL
- **Vector DB**: Pinecone (for RAG)
- **Real-time**: WebSocket

## License

MIT
