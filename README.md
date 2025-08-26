# 🧠 Smart Content Moderator API

A 1-Day Python Take-Home Assignment — combining FastAPI, OpenAI, Slack, and BrevoMail to build a real-world content moderation backend with notifications and analytics.

---

## 📦 Overview

This project analyzes user-submitted **text and image content** for inappropriate material using AI (OpenAI GPT-4), stores results in a database, sends alerts via **Slack and email**, and provides **analytics summaries** per user.

Built with:
- ✅ FastAPI + SQLModel + asyncpg
- 🐳 Docker + Docker Compose
- 📧 Slack Webhooks + Brevo SMTP
- 🧠 OpenAI GPT-4o

---

## 🚀 Features

- 🔍 Text & image moderation via LLM and heuristics
- 📩 Slack/email alerts for flagged content
- 📊 Analytics dashboard per user
- 🧪 Async-safe architecture with clean separation of concerns
- 🐳 Dockerized for reproducible deployment

---

## 🗂️ Project Structure

```bash
app/
├── main.py              # FastAPI app entrypoint
├── config.py            # Env config loader
├── database.py          # Async DB engine
├── schemas.py           # Pydantic request/response models
├── models/              # SQLModel DB tables
├── routers/             # API endpoints
├── services/            # Classification logic
├── utils/               # Notification helpers
├── tests/               # Async test suite
```

---

## 🔧 Setup Instructions

### 1. Clone the repo

```bash
git clone https://github.com/Dno-J/smart-moderator.git
cd smart-moderator
```

### 2. Create your `.env` file

Copy `.env.template` and fill in your credentials:

```bash
cp .env.template .env
```

### 3. Run locally (SQLite)

```bash
uvicorn app.main:app --reload
```

### 4. Run with Docker (PostgreSQL)

```bash
docker-compose up --build
```

---

## 📮 API Endpoints

### `POST /api/v1/moderate/text`

```json
{
  "email": "user@example.com",
  "content": "You are an idiot!"
}
```

### `POST /api/v1/moderate/image`

```json
{
  "email": "user@example.com",
  "image_url": "https://example.com/image.jpg"
}
```

### `GET /api/v1/analytics/summary?user=user@example.com`

Returns moderation stats:
```json
{
  "user": "user@example.com",
  "total_requests": 4,
  "flagged": 4,
  "safe": 0,
  "by_classification": {
    "toxic": 2,
    "spam": 1,
    "harassment": 1
  },
  "avg_confidence": 0.92,
  "recent": [...]
}
```

---

## 🧪 Testing

Tests are scaffolded for moderation, notifications, and analytics.  
Some tests may fail without full infra (e.g. DB, network mocks).  
See `app/tests/test_moderation_notifications.py`.

---

## 🧠 Dev Mindset

This project emphasizes:
- Explicit config hygiene
- Modular architecture
- Reproducible Docker workflows
- Real-world deployment readiness

Built using **Cursor + Copilot** for rapid iteration and clarity.

---

## 📄 Database Schema

- `moderation_requests`  
  `id`, `content_type`, `content_hash`, `status`, `created_at`

- `moderation_results`  
  `request_id`, `classification`, `confidence`, `reasoning`, `llm_response`

- `notification_logs`  
  `request_id`, `channel`, `status`, `sent_at`

---

## 📜 Requirements

See `requirements.txt` for full list.

```txt
fastapi
uvicorn[standard]
sqlmodel
sqlalchemy
asyncpg
aiosqlite
requests
python-dotenv
pydantic
pydantic[email]
openai>=1.30.0
```

---

## ✅ Submission Notes

- Implemented core endpoints and integrations
- Used OpenAI for text moderation
- Slack + Brevo email notifications are functional
- Dockerized with PostgreSQL support
- SQLite fallback for local testing
- Tests included but may require infra setup

---
