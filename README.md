# Financial Chatbot

A full-stack financial data chatbot with natural language query capabilities, role-based access control, and Docker deployment.

## Features

- 🤖 **Natural Language Queries**: Ask questions about your financial data in plain English
- 🔐 **Role-Based Access Control**: Four user roles (Admin, Manager, Analyst, Viewer) with different data access levels
- 🚀 **Local LLM Integration**: Uses Ollama with Mistral for privacy-focused AI processing
- 📊 **Large Dataset Support**: Optimized for 100k+ rows with pagination and indexing
- 🐳 **Docker Ready**: Full containerized deployment with docker-compose

## Tech Stack

- **Backend**: Python FastAPI, SQLAlchemy, JWT Authentication
- **Frontend**: React, Vite, Modern Glassmorphism UI
- **Database**: MySQL 8.0
- **LLM**: Ollama with Mistral model
- **Deployment**: Docker, Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- At least 8GB RAM (16GB recommended for LLM)
- NVIDIA GPU (optional, for faster LLM inference)

### 1. Clone and Configure

```bash
cd "bot final"

# Copy environment file
cp .env.example .env

# Edit .env with your settings
```

### 2. Pull Ollama Model (Required)

Before starting, you need to pull the Mistral model:

```bash
# If running Ollama locally
ollama pull mistral

# Or if using Docker
docker run -d --name ollama ollama/ollama
docker exec ollama ollama pull mistral
```

### 3. Start with Docker Compose

```bash
docker-compose up --build
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/docs
- **Ollama**: http://localhost:11434

### Default Login Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| manager | manager123 | Manager |
| analyst | analyst123 | Analyst |

## Development Setup

### Backend (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (React + Vite)

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### Database

Ensure MySQL is running and accessible:

```bash
# Using Docker
docker run -d -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=financial_chatbot \
  --name mysql_db mysql:8.0

# Initialize with sample data
mysql -u root -p financial_chatbot < init-db.sql
```

## Role-Based Access Control

| Role | Access Level |
|------|-------------|
| **Admin** | Full access to all columns including sensitive cost data |
| **Manager** | Business metrics, revenue, margin, FTE data |
| **Analyst** | Project info, basic metrics, limited financial |
| **Viewer** | Read-only aggregated data only |

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Chat
- `POST /api/chat/message` - Send natural language query
- `GET /api/chat/health` - Check LLM availability

### Financials
- `GET /api/financials/data` - Get financial data with filters
- `GET /api/financials/summary` - Get summary statistics
- `GET /api/financials/columns` - Get accessible columns for role

## Project Structure

```
bot final/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI entry point
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # MySQL connection
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── routers/          # API routes
│   │   ├── services/         # Business logic
│   │   └── utils/            # RBAC utilities
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── contexts/         # Auth context
│   │   ├── services/         # API client
│   │   └── App.jsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── init-db.sql
└── README.md
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| MYSQL_HOST | MySQL host | localhost |
| MYSQL_PORT | MySQL port | 3306 |
| MYSQL_USER | Database user | chatbot_user |
| MYSQL_PASSWORD | Database password | - |
| MYSQL_DATABASE | Database name | financial_chatbot |
| JWT_SECRET_KEY | JWT signing key | - |
| OLLAMA_BASE_URL | Ollama API URL | http://localhost:11434 |
| OLLAMA_MODEL | LLM model to use | mistral |

## License

MIT License
