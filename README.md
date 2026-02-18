# AegisAI Core - Five Pillar Trust Evaluation Engine

Production-grade trust evaluation API with Five-Pillar architecture.

## Architecture

```
src/
├── api/              # HTTP controllers
├── services/         # Business logic layer
├── middlewares/      # Auth, error handling
├── validators/       # Request/response schemas
├── utils/            # Utilities
├── domain/           # Core domain types
├── pillars/          # Pillar engine interfaces
└── types/            # Scoring types
```

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### API Endpoint

**POST /trust/evaluate**

Evaluate trust score for an entity.

**Headers:**
```
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
```

**Request Body:**
```json
{
  "entity_id": "user-12345",
  "entity_type": "user",
  "data": {
    "email": "user@example.com",
    "ip_address": "192.168.1.1"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "request_id": "uuid",
    "entity_id": "user-12345",
    "final_score": {
      "value": 83.5,
      "confidence": 0.87,
      "risk_level": "low"
    },
    "pillar_results": { ... },
    "timestamp": "2024-01-01T00:00:00",
    "execution_time_ms": 42.5
  },
  "metadata": {
    "request_id": "uuid",
    "timestamp": "2024-01-01T00:00:00",
    "execution_time_ms": 42.5
  }
}
```

## Status

- ✅ KAN-10: Five Pillar Engine Interface Definition
- ✅ KAN-9: Trust API Core Endpoint
- ⏳ KAN-11: Orchestration Layer (pending)

## Notes

- JWT middleware uses placeholder secret (configure in production)
- TrustService returns mock data until orchestration (KAN-11) is implemented
- All endpoints are fully typed and production-ready
