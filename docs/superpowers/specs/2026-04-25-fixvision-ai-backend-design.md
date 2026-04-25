# FixVision AI — Backend Design Specification

**Date:** 2026-04-25  
**Scope:** Backend only (no frontend)  
**Principles:** SOLID throughout  
**Status:** Approved

---

## 1. Project Goal

A backend service for a **Scientific Protocol Generator**. Scientists submit a research hypothesis; the system analyses it, checks the literature for novelty, then generates a comprehensive experiment plan (protocol, materials, budget, timeline, validation approach) using a multi-agent LangGraph pipeline. Scientists can edit the plan, and every correction is stored as a training signal for future generations.

---

## 2. Decisions Log

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Auth | API-key-based (`X-API-Key` header) | Multi-user, no login UI needed for pure API |
| Background tasks | Celery + Redis | Production-grade, retry/status tracking |
| Literature search | Semantic Scholar API + arXiv API | Free, no key needed, good academic coverage |
| Agent architecture | LangGraph multi-agent, configurable via YAML | New domain = YAML entry, zero code change |
| Feedback loop | Structured corrections + vector embeddings retrieval | Few-shot injection into future plan generation |
| Default LLM model | `gpt-4.1` (via LiteLLM, overridable in config) | User specified; swappable with one config change |

---

## 3. Architecture Overview

**Pattern:** Domain-Driven Modular Monolith

```
fixvision_ai/
├── app/
│   ├── main.py                          # FastAPI app factory + router registration
│   ├── core/
│   │   ├── config.py                    # Pydantic Settings (merges .env + config/settings.yaml)
│   │   ├── security.py                  # API key hash verification middleware
│   │   ├── dependencies.py              # FastAPI DI: db, redis, llm, embeddings
│   │   └── celery_app.py                # Celery factory (broker=Redis, backend=Redis)
│   ├── domains/
│   │   ├── question_analysis/           # Phase 1
│   │   │   ├── models.py                # QuestionAnalysis Pydantic + Mongo doc
│   │   │   ├── repository.py            # IQuestionRepository (ABC) + MongoQuestionRepository
│   │   │   ├── service.py               # QuestionAnalysisService
│   │   │   ├── tasks.py                 # Celery: analyse_question task
│   │   │   └── router.py                # POST /v1/experiments
│   │   ├── literature_search/           # Phase 2
│   │   │   ├── models.py                # NoveltyResult, SearchResult
│   │   │   ├── repository.py            # ILiteratureRepository + MongoLiteratureRepository
│   │   │   ├── service.py               # LiteratureSearchService
│   │   │   ├── tasks.py                 # Celery: run_novelty_check task
│   │   │   ├── providers/
│   │   │   │   ├── base.py              # SearchProvider (ABC)
│   │   │   │   ├── semantic_scholar.py  # SemanticScholarProvider
│   │   │   │   └── arxiv.py             # ArXivProvider
│   │   │   └── router.py                # POST/GET /v1/experiments/{id}/search
│   │   ├── protocol_generation/         # Phase 3
│   │   │   ├── models.py                # Plan, PlanSection, PlanRevision
│   │   │   ├── repository.py            # IPlanRepository + MongoPlanRepository
│   │   │   ├── service.py               # ProtocolGenerationService
│   │   │   ├── tasks.py                 # Celery: generate_plan task
│   │   │   ├── agents/
│   │   │   │   ├── orchestrator.py      # Builds LangGraph from agents.yaml
│   │   │   │   ├── specialist.py        # Generic SpecialistNode (reads YAML config)
│   │   │   │   └── tools/
│   │   │   │       ├── protocol_lookup.py   # Search protocol repositories
│   │   │   │       ├── reagent_search.py    # Search supplier databases
│   │   │   │       ├── supplier_lookup.py   # Catalog number + supplier resolution
│   │   │   │       ├── cost_estimator.py    # Budget line-item estimation
│   │   │   │       └── timeline_builder.py  # Phased timeline construction
│   │   │   └── router.py                # POST/GET /v1/experiments/{id}/generate, PATCH plan
│   │   └── feedback/                    # Feedback + learning loop
│   │       ├── models.py                # FeedbackCorrection, PlanRevision
│   │       ├── repository.py            # IFeedbackRepository + MongoFeedbackRepository
│   │       ├── service.py               # FeedbackService (store + embed + retrieve)
│   │       └── router.py                # POST /v1/experiments/{id}/feedback, GET revisions
│   └── shared/
│       ├── llm.py                       # LiteLLMGateway (wraps litellm.acompletion)
│       ├── embeddings.py                # EmbeddingService (ABC + LiteLLM impl)
│       └── vector_store.py              # VectorStore (ABC + MongoDB Atlas impl)
├── config/
│   ├── settings.yaml                    # All non-secret configuration
│   └── agents.yaml                      # Specialist agent definitions
├── tests/
│   ├── unit/                            # Per-domain unit tests (mocked deps)
│   └── integration/                     # Full-stack tests with testcontainers
├── docker-compose.yml                   # MongoDB + Redis + API + Worker
├── pyproject.toml
└── .env.example                         # Template for secrets
```

---

## 4. Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API framework | FastAPI | REST API, auto-generated OpenAPI schema |
| Database | MongoDB (motor, async) | Primary document store for all domains |
| Cache / Broker | Redis | Celery broker + result backend + TTL cache |
| Task queue | Celery | Background tasks for Phase 1 & 2 |
| LLM gateway | LiteLLM | Unified model interface, default `gpt-4.1` |
| Agent framework | LangGraph | Multi-agent orchestration for Phase 3 |
| Embeddings | LiteLLM embedding endpoint | Feedback vector search |
| Vector search | MongoDB Atlas Vector Search | Retrieve relevant past corrections |
| Containerisation | Docker Compose | Local dev + CI |

---

## 5. API Contract (OpenAPI)

All requests require header: `X-API-Key: <key>`  
OpenAPI schema auto-served at `/openapi.json` and `/docs`.

| Method | Path | Phase | Background? |
|--------|------|-------|-------------|
| `POST` | `/v1/experiments` | 1 | Yes — returns `task_id` |
| `GET` | `/v1/experiments/{id}` | — | Poll full experiment doc |
| `POST` | `/v1/experiments/{id}/search` | 2 | Yes — returns `task_id` |
| `GET` | `/v1/experiments/{id}/search` | 2 | Poll novelty result |
| `POST` | `/v1/experiments/{id}/generate` | 3 | Yes — returns `task_id` |
| `GET` | `/v1/experiments/{id}/plan` | 3 | Poll generated plan |
| `PATCH` | `/v1/experiments/{id}/plan` | 3 | Sync — update plan sections |
| `GET` | `/v1/experiments/{id}/revisions` | 3 | Full audit trail |
| `POST` | `/v1/experiments/{id}/feedback` | Stretch | Sync — store + embed corrections |
| `GET` | `/v1/tasks/{task_id}` | — | Celery task status polling |
| `POST` | `/v1/keys` | Auth | Create API key |

---

## 6. Data Models (MongoDB Collections)

### `experiments`
```
_id, api_key_id, status: "pending"|"analysing"|"ready_for_search"|"searching"|
                          "ready_for_generation"|"generating"|"complete"|"failed",
created_at, updated_at,
question: {
    raw_text, domain, keywords[], area_of_work,
    hypothesis_components: { subject, intervention, outcome, measurement, mechanism },
    analysed_at
},
novelty_check: {
    signal: "not_found"|"similar_exists"|"exact_match",
    references: [{ title, authors, url, source, relevance_score }],
    checked_at
},
plan: {
    version: int,
    protocol: [{ step_number, title, description, duration_minutes, notes }],
    materials: [{ name, catalog_number, supplier, quantity, unit, estimated_cost_usd }],
    budget: { line_items: [{ category, description, cost_usd }], total_usd },
    timeline: [{ phase, description, duration_days, dependencies[], start_day }],
    validation_approach: { success_criteria[], failure_criteria[], measurement_methods[] },
    generated_at
}
```

### `plan_revisions`
```
_id, experiment_id, version, section: "protocol"|"materials"|"budget"|"timeline"|"validation",
before (object), after (object), reason (string), revised_by_key_id, revised_at
```

### `feedback_corrections`
```
_id, experiment_id, domain, experiment_type,
corrections: [{ section, original, corrected, annotation }],
embedding_vector: float[],
created_at
```

### `api_keys`
```
_id, key_hash (sha256), label, created_at, last_used_at, is_active
```

---

## 7. SOLID Design Patterns

### Single Responsibility
- `ExperimentRepository` — only reads/writes the `experiments` collection
- `NoveltyCheckService` — only produces novelty signals
- `LiteLLMGateway` — only wraps `litellm.acompletion` / `litellm.aembedding`
- `CeleryTaskDispatcher` — only enqueues tasks; never contains business logic

### Open/Closed
- `SearchProvider (ABC)` — closed for modification, open for extension:
  ```python
  class SearchProvider(ABC):
      @abstractmethod
      async def search(self, query: str, limit: int) -> list[SearchResult]: ...
  ```
- New provider = new class, no changes to `LiteratureSearchService`

### Liskov Substitution
- `SemanticScholarProvider` and `ArXivProvider` fully honour `SearchProvider` contract
- `MongoExperimentRepository` fully honours `IExperimentRepository` contract

### Interface Segregation
- Separate `IExperimentRepository`, `ILiteratureRepository`, `IPlanRepository`, `IFeedbackRepository`
- No service depends on methods it doesn't use

### Dependency Inversion
- All services receive dependencies via constructor injection
- FastAPI `Depends()` wires concrete implementations at request time
- Swapping MongoDB → any other store = change `dependencies.py` only

---

## 8. LangGraph Agent Architecture

`config/agents.yaml` drives the graph at startup — no code changes needed to add a specialist:

```yaml
orchestrator:
  system_prompt: "You are a scientific protocol orchestrator..."
  max_iterations: 10

specialists:
  - id: biologist
    display_name: "Biologist"
    system_prompt: "You are a senior experimental biologist specialising in in-vivo studies..."
    tools: [protocol_lookup, reagent_search]
  - id: chemist
    display_name: "Chemist"
    system_prompt: "You are an expert synthetic and analytical chemist..."
    tools: [reagent_search, supplier_lookup]
  - id: budget_analyst
    display_name: "Budget Analyst"
    system_prompt: "You produce accurate, itemised experiment budgets..."
    tools: [supplier_lookup, cost_estimator]
  - id: timeline_planner
    display_name: "Timeline Planner"
    system_prompt: "You build phased experiment timelines with dependencies..."
    tools: [timeline_builder]
```

**Graph flow:**
1. `OrchestratorNode` receives experiment context + novelty references
2. Routes to relevant `SpecialistNode`s (parallel where possible)
3. Each specialist returns its section of the plan
4. `OrchestratorNode` merges, validates, produces final `Plan` object
5. Before generation: relevant `FeedbackCorrections` are retrieved by vector similarity and injected as few-shot examples into each specialist's context

---

## 9. Configuration

### `.env` (secrets only)
```
MONGODB_URI=mongodb+srv://...
REDIS_URL=redis://...
LITELLM_API_KEY=sk-...
ADMIN_API_KEY=...              # bootstrap key; always valid; used to create other keys
SEMANTIC_SCHOLAR_API_KEY=...   # optional, raises rate limits
```

### `config/settings.yaml` (all non-secrets)
```yaml
app:
  title: "FixVision AI"
  version: "1.0.0"
  api_v1_prefix: "/v1"

llm:
  model: "gpt-4.1"             # LiteLLM model identifier — change to any supported model
  temperature: 0.2
  max_tokens: 8192
  embedding_model: "text-embedding-3-small"

search:
  semantic_scholar_limit: 10
  arxiv_limit: 10
  relevance_threshold: 0.75
  cache_ttl_seconds: 3600

celery:
  task_soft_time_limit: 300
  task_time_limit: 360

feedback:
  top_k_corrections: 5
  similarity_threshold: 0.80

vector_store:
  provider: "mongodb_atlas"   # or "qdrant"
  index_name: "feedback_index"
  dimensions: 1536
```

---

## 10. Error Handling

- All Celery tasks: catch exceptions, update `experiment.status = "failed"` with error message
- All external API calls (LiteLLM, Semantic Scholar, arXiv): retry with exponential backoff via Celery `autoretry_for`
- FastAPI global exception handler: maps domain exceptions to HTTP status codes
- Repository layer: wraps `motor` exceptions in domain-specific exceptions (never leaks DB errors to API layer)

---

## 11. Testing Strategy

- **Unit tests** — each service tested in isolation with mocked repositories and mocked `LiteLLMGateway`
- **Integration tests** — `testcontainers-python` spins up real MongoDB + Redis; tests full task flow
- **Contract test** — `openapi.json` snapshot test to catch accidental API breakage

---

## 12. Out of Scope

- Frontend (any UI)
- Fine-tuning pipeline execution (data is collected and formatted for it, but not triggered)
- Deployment / CI/CD configuration beyond Docker Compose
