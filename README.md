# Darkz Orchestration

A hierarchical multi-agent orchestration system that simulates a full AI startup with **42 specialized AI agents** across **12 departments**, coordinated by department orchestrators and a master orchestrator. Each agent has a unique personality, expertise, decision boundaries, and task capabilities — all defined in YAML and powered by any LLM provider.

Send a natural language request and watch it get classified, routed through the organizational hierarchy, and answered by the most qualified agent.

---

## Table of Contents

- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [The Org Chart — All 42 Agents](#the-org-chart--all-42-agents)
- [Use Cases & Examples](#use-cases--examples)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)
- [WebSocket API](#websocket-api)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Agent Definition System](#agent-definition-system)
- [How Routing Works](#how-routing-works)
- [Inter-Agent Messaging](#inter-agent-messaging)
- [Running Tests](#running-tests)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [License](#license)

---

## How It Works

1. **You send a message** — "Research the latest transformer architectures" or "Draft a sales proposal for Acme Corp"
2. **Master Orchestrator classifies intent** — Uses regex pattern matching with confidence scoring to determine which department handles the request
3. **Department Orchestrator selects the agent** — Routes to the most qualified specialist within the department
4. **Agent processes with full context** — The agent receives the message along with its unique personality, expertise areas, tools, tasks, and decision boundaries — all injected as a system prompt
5. **Response returns with routing metadata** — You see which department and agent handled the request, along with the model used and token usage

```
User: "Design a new onboarding flow for enterprise customers"

  → Master Orchestrator: "This matches 'design|wireframe|prototype|UI|UX'"
    → Design Department Orchestrator: "This matches 'user flow|onboarding|UX'"
      → Product Designer Agent (personality: empathetic, user-centered, data-informed)
        → Responds with full UX expertise and awareness of its decision boundaries
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Next.js Frontend                      │
│    Chat Interface │ Agent Browser │ Workflow Viewer      │
└────────────────────────┬────────────────────────────────┘
                         │ REST + WebSocket
┌────────────────────────┴────────────────────────────────┐
│                    FastAPI Backend                        │
│                                                          │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────┐  │
│  │  API Layer   │  │  Orchestration  │  │  Message    │  │
│  │  (REST/WS)   │  │  Engine         │  │  Bus        │  │
│  │              │  │                 │  │  (Redis)    │  │
│  │  /api/chat   │  │  Master Router  │  │             │  │
│  │  /api/agents │  │  Dept Routers   │  │  pub/sub    │  │
│  │  /ws/chat    │  │  Agent Runtimes │  │  channels   │  │
│  └──────────────┘  └─────────────────┘  └────────────┘  │
│                                                          │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────┐  │
│  │  LLM Layer   │  │  YAML Loader    │  │  State     │  │
│  │  (LiteLLM)   │  │                 │  │  Manager   │  │
│  │              │  │  97 YAML files  │  │            │  │
│  │  Claude      │  │  42 agents      │  │  Postgres  │  │
│  │  OpenAI      │  │  12 orchestrs   │  │  Redis     │  │
│  │  Ollama      │  │  1 master       │  │            │  │
│  └──────────────┘  └─────────────────┘  └────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**Key design decisions:**
- **Config-driven agents** — All 42 agents are defined in YAML, not code. Add or modify agents by editing files.
- **Multi-provider LLM** — Switch between Claude, GPT-4o, Llama, or any LiteLLM-supported model per agent or globally.
- **Hierarchical routing** — 3-level routing (master → department → agent) with regex pattern matching and confidence scoring.
- **Personality-rich agents** — Each agent has a distinct identity, tone, communication style, values, and decision boundaries.

---

## The Org Chart — All 42 Agents

### Engineering & AI Research (9 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| AI Research Scientist | `ai_research_scientist` | Literature review, experiment design, architecture exploration, training runs |
| ML Engineer | `ml_engineer` | Model optimization, inference pipelines, A/B testing, model deployment |
| Backend Engineer | `backend_engineer` | API development, database design, microservices, system architecture |
| Frontend Engineer | `frontend_engineer` | UI development, component libraries, performance optimization |
| Data Engineer | `data_engineer` | Data pipelines, ETL/ELT, data warehousing, stream processing |
| DevOps/MLOps Engineer | `devops_mlops_engineer` | CI/CD, infrastructure, monitoring, ML pipeline orchestration |
| Platform & Infra Engineer | `platform_infra_engineer` | Cloud architecture, scaling, cost optimization, service mesh |
| Security Engineer | `security_engineer` | Security audits, pen testing, compliance, incident response |
| QA & Test Engineer | `qa_test_engineer` | Test strategy, automation, regression testing, load testing |

### Data & Analytics (4 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Data Scientist | `data_scientist` | Statistical modeling, feature engineering, experiment analysis |
| Data Analyst | `data_analyst` | Business intelligence, dashboards, ad-hoc analysis, KPI tracking |
| Analytics Engineer | `analytics_engineer` | Data modeling, dbt pipelines, metric definitions, data quality |
| Annotation Ops Manager | `annotation_ops_manager` | Labeling pipelines, quality assurance, annotation guidelines |

### Product (3 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Product Manager | `product_manager` | Roadmap planning, user stories, prioritization, launch planning |
| Technical Product Manager | `technical_product_manager` | API specs, technical requirements, platform strategy |
| AI Product Manager | `ai_product_manager` | AI feature design, model requirements, evaluation criteria |

### Design (3 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Product Designer | `product_designer` | UX research, wireframes, prototypes, user testing |
| Brand Designer | `brand_designer` | Visual identity, marketing assets, brand guidelines |
| Design System Lead | `design_system_lead` | Component library, design tokens, accessibility standards |

### Go-to-Market & Sales (4 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Sales Development Rep | `sales_development_rep` | Prospecting, outreach sequences, qualification |
| Account Executive | `account_executive` | Discovery calls, demos, proposals, negotiation, closing |
| Solutions Engineer | `solutions_engineer` | Technical demos, POCs, integration architecture, RFP responses |
| Partnerships & BD Manager | `partnerships_bd_manager` | Partner sourcing, deal structuring, ecosystem strategy |

### Marketing & Growth (5 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Content Marketer | `content_marketer` | Blog posts, whitepapers, case studies, SEO content |
| Growth Marketer | `growth_marketer` | Growth experiments, funnel optimization, paid acquisition |
| Developer Relations | `developer_relations` | Documentation, tutorials, community management, hackathons |
| Product Marketing Manager | `product_marketing_manager` | Positioning, messaging, competitive analysis, launches |
| Communications Manager | `communications_manager` | Press releases, media relations, crisis communications |

### Customer Success & Support (2 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Customer Success Manager | `customer_success_manager` | Onboarding, health scoring, expansion, renewal |
| Customer Support Agent | `customer_support_agent` | Ticket resolution, troubleshooting, knowledge base |

### Trust, Safety & Responsible AI (2 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Trust & Safety Lead | `trust_safety_lead` | Content moderation, abuse detection, safety policies |
| Responsible AI Lead | `responsible_ai_lead` | Bias auditing, fairness metrics, ethical review, red-teaming |

### Operations & Strategy (2 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Chief of Staff | `chief_of_staff` | OKR tracking, cross-functional coordination, board prep |
| Business Operations Manager | `business_operations_manager` | Process optimization, vendor management, procurement |

### People & Talent (3 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Technical Recruiter | `technical_recruiter` | Sourcing, screening, interview coordination, offer management |
| People Ops Manager | `people_ops_manager` | Benefits, compliance, performance reviews, employee experience |
| Talent Brand Manager | `talent_brand_manager` | Employer branding, careers page, recruitment marketing |

### Finance & Legal (2 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| Finance Lead | `finance_lead` | Budget planning, financial modeling, runway analysis, reporting |
| Legal Counsel | `legal_counsel` | Contracts, IP protection, compliance, privacy policy |

### Executive Leadership (3 agents)
| Agent | Role | Key Tasks |
|-------|------|-----------|
| CEO | `ceo_agent` | Company strategy, fundraising, board management, culture |
| CTO | `cto_agent` | Technical vision, architecture decisions, build vs buy |
| VP of Engineering | `vp_engineering_agent` | Team structure, engineering processes, delivery management |

---

## Use Cases & Examples

### 1. Engineering — Research a new ML architecture

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Research the latest state-space model architectures like Mamba and compare them to transformers for long-context tasks"}'
```

**Response:**
```json
{
  "conversation_id": "a1b2c3d4-...",
  "response": "I'll provide a comprehensive comparison of state-space models (SSMs) vs transformers for long-context tasks...",
  "routed_to": "engineering",
  "agent": "ai_research_scientist",
  "model": "claude-sonnet-4-6",
  "usage": { "prompt_tokens": 847, "completion_tokens": 1203 }
}
```

### 2. Product — Prioritize the next sprint

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Help me prioritize features for next sprint. We have: real-time collaboration, API rate limiting, SSO integration, and dark mode. Our north star metric is enterprise deal velocity."}'
```

Routes to: `product` department → `product_manager` agent

### 3. Sales — Draft a proposal

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Draft a sales proposal for Acme Corp. They are a Fortune 500 company looking for an AI-powered customer support solution. Deal size is $500K ARR."}'
```

Routes to: `sales` department → `account_executive` agent

### 4. Marketing — Create a content strategy

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a content marketing strategy for our developer platform launch. Target audience is ML engineers at mid-market companies."}'
```

Routes to: `marketing` department → `content_marketer` agent

### 5. Trust & Safety — Evaluate model bias

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Audit our classification model for demographic bias. We need a fairness evaluation across gender, age, and ethnicity before the next release."}'
```

Routes to: `trust_safety` department → `responsible_ai_lead` agent

### 6. Finance — Analyze runway

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Calculate our current runway based on $4.2M in the bank, $380K monthly burn rate, and projected revenue growth of 15% MoM starting at $45K MRR."}'
```

Routes to: `finance_legal` department → `finance_lead` agent

### 7. Executive — Plan a fundraise

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "We need to prepare for a Series A fundraise. What should our strategy be given we have 18 months of runway and $2M ARR?"}'
```

Routes to: `executive` department → `ceo_agent` agent

### 8. People & Talent — Hire an ML engineer

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Help me recruit a senior ML engineer. We need someone with experience in LLM fine-tuning and production inference optimization."}'
```

Routes to: `people_talent` department → `technical_recruiter` agent

### 9. Design — Build a design system

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Design a component library for our SaaS dashboard. We need a consistent design system with tokens for spacing, color, and typography."}'
```

Routes to: `design` department → `design_system_lead` agent

### 10. Multi-turn conversation

```bash
# First message
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are the best practices for deploying LLMs in production?"}'

# Continue the conversation using the returned conversation_id
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How would you handle autoscaling for bursty inference traffic?",
    "conversation_id": "a1b2c3d4-..."
  }'
```

The agent retains conversation context across turns, so follow-up questions build on previous responses.

---

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 22+
- Docker & Docker Compose
- An API key for at least one LLM provider (Anthropic, OpenAI, or a local Ollama instance)

### 1. Clone the repository

```bash
git clone https://github.com/darkzOGx/darkz-orchestration.git
cd darkz-orchestration
```

### 2. Start infrastructure (PostgreSQL + Redis)

```bash
docker compose up -d
```

### 3. Set up the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

Edit `.env` with your API keys:
```env
DATABASE_URL=postgresql+asyncpg://darkz:darkz_dev@localhost:5432/darkz_orchestration
REDIS_URL=redis://localhost:6379/0
ANTHROPIC_API_KEY=sk-ant-your-key-here
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_LLM_MODEL=claude-sonnet-4-6
```

Start the backend:
```bash
uvicorn src.api.main:app --reload
```

The API is now running at **http://localhost:8000**. Open **http://localhost:8000/docs** for interactive Swagger documentation.

### 4. Set up the frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard is now running at **http://localhost:3000**.

### 5. Send your first message

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is our engineering team structure and what can each agent do?"}'
```

---

## API Reference

### `POST /api/chat`

Send a message through the orchestration hierarchy.

**Request body:**
```json
{
  "message": "Your natural language request",
  "conversation_id": "optional-uuid-for-multi-turn"
}
```

**Response:**
```json
{
  "conversation_id": "uuid",
  "response": "Agent's response text",
  "routed_to": "department_name",
  "agent": "agent_role",
  "model": "claude-sonnet-4-6",
  "usage": {
    "prompt_tokens": 847,
    "completion_tokens": 523
  }
}
```

### `GET /api/agents`

List all 42 agents with their roles, departments, and tasks.

**Response:**
```json
[
  {
    "role": "ai_research_scientist",
    "name": "AIResearchScientist",
    "department": "engineering",
    "tasks": ["literature_review", "experiment_design", "architecture_exploration", "..."]
  },
  ...
]
```

### `GET /api/departments`

List all 12 departments with their orchestrators and agent rosters.

**Response:**
```json
[
  {
    "name": "EngineeringOrchestrator",
    "department": "Engineering & AI Research",
    "agents": ["ai_research_scientist", "ml_engineer", "backend_engineer", "..."]
  },
  ...
]
```

### `GET /api/health`

Health check endpoint. Returns `{ "status": "healthy" }`.

---

## WebSocket API

### `ws://localhost:8000/ws/chat`

Real-time chat with streaming responses.

```javascript
const ws = new WebSocket("ws://localhost:8000/ws/chat");

ws.onopen = () => {
  ws.send(JSON.stringify({
    message: "Research the latest transformer architectures",
    conversation_id: null
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`[${data.routed_to}/${data.agent}]: ${data.response}`);
};
```

### `ws://localhost:8000/ws/events`

Live agent activity feed. Connect to receive broadcasts of agent activity across the system.

---

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | *(required)* | PostgreSQL connection string |
| `REDIS_URL` | *(required)* | Redis connection string |
| `ANTHROPIC_API_KEY` | `""` | Anthropic API key for Claude models |
| `OPENAI_API_KEY` | `""` | OpenAI API key for GPT models |
| `DEFAULT_LLM_PROVIDER` | `anthropic` | Default LLM provider (`anthropic`, `openai`, `ollama`) |
| `DEFAULT_LLM_MODEL` | `claude-sonnet-4-6` | Default model identifier |
| `AGENTS_DIR` | `src/agents/definitions` | Path to agent YAML definitions |
| `MAX_CONCURRENT_DEPARTMENTS` | `5` | Max departments processed in parallel |
| `DEBUG` | `false` | Enable debug logging |

### Using Different LLM Providers

**Anthropic Claude:**
```env
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_LLM_MODEL=claude-sonnet-4-6
ANTHROPIC_API_KEY=sk-ant-...
```

**OpenAI GPT-4o:**
```env
DEFAULT_LLM_PROVIDER=openai
DEFAULT_LLM_MODEL=gpt-4o
OPENAI_API_KEY=sk-...
```

**Local Ollama (free, no API key):**
```env
DEFAULT_LLM_PROVIDER=ollama
DEFAULT_LLM_MODEL=ollama/llama3.1
```

**Per-agent model overrides** can be configured by passing `model_override` when constructing an `AgentRuntime`. For example, you could run the CEO agent on Claude Opus while running support agents on Haiku for cost efficiency.

---

## Project Structure

```
darkz-orchestration/
├── backend/
│   ├── src/
│   │   ├── api/                    # FastAPI application
│   │   │   ├── main.py             # App factory, lifespan, CORS
│   │   │   └── routes/
│   │   │       ├── chat.py         # POST /api/chat
│   │   │       ├── agents.py       # GET /api/agents, /api/departments
│   │   │       └── websocket.py    # WS /ws/chat, /ws/events
│   │   ├── engine/                 # Core orchestration engine
│   │   │   ├── schemas.py          # Pydantic models (SoulConfig, AgentConfig, RoutingRule)
│   │   │   ├── loader.py           # YAML file loader
│   │   │   ├── llm.py              # LiteLLM provider abstraction
│   │   │   ├── agent_runtime.py    # Agent execution with system prompt construction
│   │   │   ├── router.py           # Regex pattern routing with confidence scoring
│   │   │   └── orchestrator.py     # OrchestrationEngine tying it all together
│   │   ├── messaging/              # Inter-agent communication
│   │   │   ├── schemas.py          # AgentMessage, MessageType, Priority
│   │   │   └── bus.py              # Redis pub/sub message bus
│   │   ├── models/                 # SQLAlchemy database models
│   │   │   ├── agent.py            # Agent registry
│   │   │   ├── conversation.py     # Conversation threads
│   │   │   ├── message.py          # Message history with types and priorities
│   │   │   ├── task.py             # Task tracking with SLA
│   │   │   ├── shared_state.py     # Key-value shared context
│   │   │   └── workflow.py         # Multi-step workflow instances
│   │   ├── agents/definitions/     # 97 YAML files defining all agents
│   │   │   ├── master_orchestrator.yaml
│   │   │   ├── engineering/        # 9 agents + orchestrator
│   │   │   ├── data_analytics/     # 4 agents + orchestrator
│   │   │   ├── product/            # 3 agents + orchestrator
│   │   │   ├── design/             # 3 agents + orchestrator
│   │   │   ├── sales/              # 4 agents + orchestrator
│   │   │   ├── marketing/          # 5 agents + orchestrator
│   │   │   ├── customer_success/   # 2 agents + orchestrator
│   │   │   ├── trust_safety/       # 2 agents + orchestrator
│   │   │   ├── operations/         # 2 agents + orchestrator
│   │   │   ├── people_talent/      # 3 agents + orchestrator
│   │   │   ├── finance_legal/      # 2 agents + orchestrator
│   │   │   └── executive/          # 3 agents + orchestrator
│   │   ├── config.py               # Pydantic Settings
│   │   └── database.py             # SQLAlchemy async engine
│   ├── tests/                      # 29 tests
│   ├── pyproject.toml
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx            # Chat interface
│   │   │   ├── agents/page.tsx     # Agent browser with department filter
│   │   │   └── workflows/page.tsx  # Workflow viewer (placeholder)
│   │   ├── components/
│   │   │   ├── sidebar.tsx         # Navigation sidebar
│   │   │   ├── chat-interface.tsx   # Chat UI with routing metadata
│   │   │   └── agent-card.tsx      # Agent display card
│   │   └── lib/
│   │       └── api.ts              # Backend API client
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml              # PostgreSQL 16 + Redis 7
└── docs/plans/                     # Design documents
```

---

## Agent Definition System

Every agent is defined by two YAML files:

### `soul.yaml` — Identity & Personality

Defines *who* the agent is. This becomes the system prompt.

```yaml
name: AIResearchScientist
identity: >
  You are a world-class AI research scientist at an AI-native startup.
  You live at the frontier of machine learning...

personality:
  tone: Precise, intellectually curious, methodical
  communication_style: >
    You explain complex ideas clearly but never oversimplify.
    You use mathematical notation when precision demands it...
  values:
    - Reproducibility over hype
    - First-principles thinking
    - Speed of iteration over perfection

expertise_areas:
  - Transformer architectures, SSMs, mixture-of-experts
  - Post-training methods (RLHF, DPO, GRPO)
  - Multimodal systems
  - Inference optimization

decision_boundaries:
  can_decide:
    - Research direction and experiment design
    - Architecture choices for prototypes
  must_escalate:
    - Decisions requiring >$50K compute spend
    - Research pivots that affect product roadmap
```

### `agent.yaml` — Capabilities & Tasks

Defines *what* the agent can do. Each task has defined inputs, outputs, and an SLA.

```yaml
name: AIResearchScientistAgent
role: ai_research_scientist
tools:
  - arxiv_search
  - code_execution
  - gpu_cluster_access
  - wandb_logger
  - benchmark_runner

tasks:
  literature_review:
    description: Survey recent papers on a given topic.
    inputs: [topic, date_range, scope]
    outputs: [literature_review_doc, recommendation_list]
    sla: 4_hours

  experiment_design:
    description: Design a rigorous experiment to test a hypothesis.
    inputs: [hypothesis, constraints, compute_budget]
    outputs: [experiment_plan, compute_estimate, timeline]
    sla: 2_hours

workflows:
  research_to_production:
    steps:
      1: literature_review
      2: experiment_design
      3: architecture_exploration
      4: training_run_management
      5: eval_and_benchmark
      6: research_writeup
      7: knowledge_transfer → handoff to ml_engineer
```

### Adding a New Agent

1. Create a new directory: `backend/src/agents/definitions/<department>/<agent_name>/`
2. Add `soul.yaml` with identity, personality, expertise, and decision boundaries
3. Add `agent.yaml` with role, tools, tasks, and workflows
4. Add a routing rule to the department's `orchestrator.yaml`
5. Restart the backend — the new agent is automatically loaded

---

## How Routing Works

Routing is a 3-level hierarchical process:

### Level 1: Master Orchestrator
The `master_orchestrator.yaml` defines regex patterns that map to departments:

```yaml
routing_rules:
  - pattern: "build|ship|deploy|code|model|train|infra"
    target: engineering_orchestrator
    confidence_threshold: 0.7
  - pattern: "sell|deal|pipeline|prospect|demo|close"
    target: sales_orchestrator
    confidence_threshold: 0.7
```

### Level 2: Department Orchestrator
Each department's `orchestrator.yaml` routes to specific agents:

```yaml
routing_rules:
  - pattern: "research|paper|architecture|state.of.the.art"
    target: ai_research_scientist
    confidence_threshold: 0.7
  - pattern: "deploy|inference|optimize|serve|latency"
    target: ml_engineer
    confidence_threshold: 0.7
```

### Level 3: Agent Runtime
The matched agent processes the message with its full personality and expertise context injected as a system prompt.

### Confidence Scoring
When multiple patterns match, the router selects the best match based on:
- **Number of regex hits** — More keyword matches = higher relevance
- **Confidence threshold** — Each rule defines its minimum confidence
- **Final score** = `matches * 0.3 + confidence_threshold` (capped at 1.0)

---

## Inter-Agent Messaging

Agents communicate via a Redis pub/sub message bus. Each message follows a structured protocol:

```python
AgentMessage(
    id="uuid",
    from_agent="ai_research_scientist",
    to_agent="ml_engineer",
    message_type="handoff",       # request | response | escalation | notification | handoff
    priority="P2",                # P0 (critical) through P4 (backlog)
    content="Research findings ready for productionization",
    payload={"model_arch": "mamba-2", "benchmark_results": {...}},
    thread_id="conversation-uuid",
    timestamp="2026-02-23T10:30:00Z"
)
```

**Priority levels:**
| Priority | Meaning | Example |
|----------|---------|---------|
| P0 | Critical — interrupt everything | Security breach, service down |
| P1 | High — respond within minutes | Customer-facing bug, data loss |
| P2 | Normal — standard workflow | Feature requests, research tasks |
| P3 | Low — when available | Documentation, minor improvements |
| P4 | Backlog — track for later | Nice-to-have ideas, tech debt |

---

## Running Tests

```bash
cd backend
pytest -v
```

The test suite (29 tests) covers:
- **Config** — Settings defaults and overrides
- **Schemas** — Pydantic model validation, system prompt generation, routing rule matching
- **Loader** — YAML agent/orchestrator loading from filesystem
- **LLM** — Provider abstraction with mocked API calls
- **Agent Runtime** — System prompt construction, conversation management
- **Router** — Pattern matching, confidence scoring, best-match selection
- **Messaging** — Message creation, serialization, enum validation
- **Orchestrator** — End-to-end engine with routing through hierarchy
- **API** — FastAPI endpoint testing (health, chat, agents)
- **Integration** — Full chat flow from HTTP request through routing to agent response

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend Framework** | FastAPI + Uvicorn | Async REST API + WebSocket |
| **LLM Integration** | LiteLLM | Multi-provider abstraction (Claude, OpenAI, Ollama, 100+ providers) |
| **Database** | PostgreSQL 16 | Persistent storage for agents, conversations, messages, tasks, workflows |
| **Cache / Messaging** | Redis 7 | Pub/sub inter-agent messaging, state caching |
| **ORM** | SQLAlchemy 2.0 | Async database access with mapped models |
| **Validation** | Pydantic v2 | Schema validation for configs, API requests, messages |
| **Frontend Framework** | Next.js 15 + React 19 | Dashboard with App Router |
| **Styling** | Tailwind CSS v4 | Utility-first CSS |
| **UI Components** | Radix UI + Lucide icons | Accessible primitives and icons |
| **State Management** | Zustand + TanStack Query | Client state + server state |
| **Infrastructure** | Docker Compose | PostgreSQL + Redis containers |

---

## Roadmap

- [ ] **Real tool integrations** — Connect agents to Slack, Jira, GitHub, and other APIs (currently tools are simulated)
- [ ] **LLM-based intent classification** — Fall back to LLM when regex patterns don't match with sufficient confidence
- [ ] **Multi-department workflows** — Execute the defined workflow sequences (product launch, incident response, etc.)
- [ ] **Persistent conversation memory** — Store and retrieve conversation history from PostgreSQL
- [ ] **Agent-to-agent handoffs** — Direct communication between agents with context transfer
- [ ] **Alembic migrations** — Database schema versioning and migration management
- [ ] **Authentication** — Multi-user support with API keys or OAuth
- [ ] **Streaming responses** — Token-by-token streaming via WebSocket
- [ ] **Agent performance metrics** — Track response times, routing accuracy, token usage per agent
- [ ] **Custom agent creation UI** — Create and modify agents from the frontend dashboard

---

## License

MIT
