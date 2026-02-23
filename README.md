# Darkz Orchestration

Hierarchical Multi-Agent Orchestration System — 42 AI agents across 12 departments, coordinated by department orchestrators and a master orchestrator.

## Architecture

- **Master Orchestrator** routes requests to departments
- **12 Department Orchestrators** route to specialized agents
- **42 Role Agents** each with unique personality, expertise, and task capabilities
- **Multi-provider LLM** support via LiteLLM (Claude, OpenAI, Ollama)

```
┌─────────────────────────────────────────────────────┐
│                  Next.js Frontend                     │
│  Dashboard │ Chat │ Agent Monitor │ Workflow Viewer   │
└──────────────────────┬──────────────────────────────┘
                       │ REST + WebSocket
┌──────────────────────┴──────────────────────────────┐
│                  FastAPI Backend                      │
│  ┌──────────┐  ┌───────────┐  ┌──────────────────┐  │
│  │ API Layer│  │ Agent     │  │ Message Router   │  │
│  │ (REST/WS)│  │ Engine    │  │ (Orchestrators)  │  │
│  └──────────┘  └───────────┘  └──────────────────┘  │
│  ┌──────────┐  ┌───────────┐  ┌──────────────────┐  │
│  │ LLM      │  │ State     │  │ Task Queue       │  │
│  │ Provider │  │ Manager   │  │ Manager          │  │
│  │ (LiteLLM)│  │           │  │                  │  │
│  └──────────┘  └───────────┘  └──────────────────┘  │
└──────────┬──────────┬─────────────┬─────────────────┘
           │          │             │
      ┌────┴───┐ ┌───┴────┐  ┌────┴────┐
      │ LLM    │ │PostgreSQL│ │  Redis  │
      │Providers│ │        │  │         │
      └────────┘ └────────┘  └─────────┘
```

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 22+
- Docker & Docker Compose

### Run with Docker

```bash
docker compose up
```

- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

### Local Development

**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # or .venv/Scripts/activate on Windows
pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your API keys
uvicorn src.api.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Run Tests

```bash
cd backend
pytest -v
```

## Departments

| Department | Agents |
|---|---|
| Engineering & AI Research | 9 agents |
| Data & Analytics | 4 agents |
| Product | 3 agents |
| Design | 3 agents |
| Go-to-Market & Sales | 4 agents |
| Marketing & Growth | 5 agents |
| Customer Success & Support | 2 agents |
| Trust, Safety & Responsible AI | 2 agents |
| Operations & Strategy | 2 agents |
| People & Talent | 3 agents |
| Finance & Legal | 2 agents |
| Executive Leadership | 3 agents |

## API

### POST /api/chat
Send a message. Automatically routed through the orchestration hierarchy.

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Research the latest transformer architectures"}'
```

### GET /api/agents
List all available agents.

### GET /api/departments
List all departments and their orchestrators.

### GET /api/health
Health check endpoint.

### WebSocket /ws/chat
Real-time chat with streaming responses.

### WebSocket /ws/events
Live agent activity feed.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2.0, LiteLLM |
| Frontend | Next.js 15, React 19, Tailwind CSS v4 |
| Database | PostgreSQL 16 |
| Messaging | Redis 7 (pub/sub) |
| LLM | Multi-provider via LiteLLM (Claude, OpenAI, Ollama) |
| Infrastructure | Docker Compose |

## License

MIT
