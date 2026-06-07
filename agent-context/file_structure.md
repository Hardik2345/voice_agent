# Repository Structure

This structure is the preferred architecture for the project.

Minor deviations are acceptable if they improve maintainability, but the ownership boundaries and separation of concerns must be preserved.

---

## Directory Ownership

### api/

Owns FastAPI endpoints only.

Responsibilities:

* Request validation
* Response formatting
* Routing

Must not contain business logic.

---

### services/

Owns orchestration and business logic.

Responsibilities:

* Voice pipeline orchestration
* Latency calculations
* Cost calculations
* Analytics generation

---

### providers/

Owns all external provider integrations.

Responsibilities:

* STT providers
* LLM providers
* TTS providers

All providers must implement common interfaces.

---

### benchmarking/

Owns provider benchmarking and cost simulation.

Responsibilities:

* Pricing registry
* Provider registry
* Cost simulation engine

Must never invoke simulated providers.

Cost comparisons should be calculated from stored usage metrics and provider pricing definitions.

---

### metrics/

Owns latency and percentile calculations.

Responsibilities:

* P50 calculations
* P95 calculations
* P99 calculations
* Aggregated latency metrics

---

### repositories/

Owns persistence logic.

Responsibilities:

* Database CRUD operations
* Query abstractions

No business logic.

---

### database/

Owns database configuration.

Responsibilities:

* SQLite setup
* Migrations
* Database initialization

---

### frontend/pages/

Owns dashboard screens.

Each page should represent a complete dashboard section.

---

### frontend/components/

Owns reusable UI building blocks.

Examples:

* KPI cards
* Charts
* Tables
* Filters

---

# Locked Repository Structure

```text
voice-agent-observability/

├── agent-context/
│   ├── project-specification.md
│   └── file_structure.md
│
├── backend/
│
│   ├── api/
│   │   ├── voice.py
│   │   ├── metrics.py
│   │   └── dashboard.py
│   │
│   ├── services/
│   │   ├── voice_pipeline.py
│   │   ├── latency_service.py
│   │   ├── cost_service.py
│   │   └── analytics_service.py
│   │
│   ├── providers/
│   │
│   │   ├── stt/
│   │   │   ├── base.py
│   │   │   └── deepgram.py
│   │   │
│   │   ├── llm/
│   │   │   ├── base.py
│   │   │   └── openai_provider.py
│   │   │
│   │   └── tts/
│   │       ├── base.py
│   │       └── cartesia.py
│   │
│   ├── benchmarking/
│   │   ├── provider_registry.py
│   │   ├── pricing_registry.py
│   │   └── cost_simulator.py
│   │
│   ├── metrics/
│   │   ├── latency.py
│   │   ├── percentiles.py
│   │   └── collectors.py
│   │
│   ├── models/
│   │   ├── request.py
│   │   ├── metrics.py
│   │   ├── cost.py
│   │   └── provider_usage.py
│   │
│   ├── database/
│   │   ├── sqlite.py
│   │   └── migrations/
│   │
│   ├── repositories/
│   │   ├── requests_repo.py
│   │   ├── metrics_repo.py
│   │   └── provider_repo.py
│   │
│   ├── utils/
│   │   ├── logging.py
│   │   ├── timer.py
│   │   └── ids.py
│   │
│   ├── tests/
│   │
│   ├── main.py
│   │
│   └── requirements.txt
│
├── frontend/
│
│   ├── public/
│   │
│   ├── src/
│   │
│   │   ├── pages/
│   │   │   ├── Overview.tsx
│   │   │   ├── Latency.tsx
│   │   │   ├── Costs.tsx
│   │   │   ├── Requests.tsx
│   │   │   └── ProviderBenchmarking.tsx
│   │   │
│   │   ├── components/
│   │   │   ├── KPICards/
│   │   │   ├── Charts/
│   │   │   ├── Tables/
│   │   │   └── Filters/
│   │   │
│   │   ├── hooks/
│   │   │
│   │   ├── types/
│   │   │
│   │   ├── services/
│   │   │   └── api.ts
│   │   │
│   │   └── App.tsx
│   │
│   ├── package.json
│   │
│   └── vite.config.ts
│
├── research/
│   ├── provider-comparison.md
│   ├── latency-analysis.md
│   └── learnings.md
│
├── demo/
│   ├── screenshots/
│   └── recording/
│
├── README.md
├── .env.example
├── .gitignore
└── docker-compose.yml
```
