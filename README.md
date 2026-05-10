# ⚡ TaskFlow — Smart Task Management System

A full-stack Python web application built with Flask, PostgreSQL, WebSockets, Pandas/NumPy analytics, and a modern dark-themed dashboard.

---

## 🗂️ Project Structure

```
smart_task_manager/
├── app/
│   ├── __init__.py          # App factory
│   ├── config.py            # Configuration classes
│   ├── models.py            # SQLAlchemy models (User, Task)
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py        # Register / Login / Logout / Refresh
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── routes.py        # CRUD REST APIs
│   ├── analytics/
│   │   ├── __init__.py
│   │   └── routes.py        # Pandas & NumPy analytics
│   ├── websocket/
│   │   ├── __init__.py
│   │   └── events.py        # SocketIO real-time events
│   ├── templates/
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   └── dashboard/
│   │       └── index.html
│   └── static/
│       └── css/
│           ├── auth.css
│           └── dashboard.css
├── run.py                   # Entry point
├── requirements.txt
├── schema.sql               # Raw PostgreSQL schema
├── .env.example
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.10+
- PostgreSQL 14+
- Git

### 2. Clone & Install

```bash
git clone <your-repo-url>
cd smart_task_manager

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Create database in PostgreSQL
psql -U postgres
CREATE DATABASE task_manager;
\q

# (Optional) Apply schema manually
psql -U postgres -d task_manager -f schema.sql
```

### 4. Environment Variables

```bash
cp .env.example .env
# Edit .env with your values:
# DATABASE_URL=postgresql://postgres:your_password@localhost:5432/task_manager
# SECRET_KEY=some-strong-random-string
# JWT_SECRET_KEY=another-strong-random-string
```

### 5. Run the App

```bash
python run.py
```

Visit **http://localhost:5001** in your browser.

---

## 🔌 REST API Reference

All task and analytics endpoints require `Authorization: Bearer <token>` header.

### Auth

| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| POST   | `/api/auth/register`  | Register new user    |
| POST   | `/api/auth/login`     | Login, get JWT       |
| POST   | `/api/auth/logout`    | Invalidate token     |
| POST   | `/api/auth/refresh`   | Refresh access token |
| GET    | `/api/auth/me`        | Get current user     |

### Tasks

| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/api/tasks/`         | Get all tasks (filterable) |
| GET    | `/api/tasks/<id>`     | Get single task          |
| POST   | `/api/tasks/`         | Add new task             |
| PUT    | `/api/tasks/<id>`     | Update task              |
| DELETE | `/api/tasks/<id>`     | Delete task              |

**Query params for GET /api/tasks/:** `?priority=high` or `?status=pending`

**Task JSON body:**
```json
{
  "title": "Fix login bug",
  "description": "Optional details",
  "priority": "high",
  "status": "pending"
}
```

### Subtasks

| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| POST   | `/api/tasks/<id>/subtasks` | Add new subtask          |
| PUT    | `/api/tasks/<id>/subtasks/<sub_id>` | Update subtask (e.g., toggle completion) |
| DELETE | `/api/tasks/<id>/subtasks/<sub_id>` | Delete subtask           |

### Analytics

| Method | Endpoint                   | Description               |
|--------|----------------------------|---------------------------|
| GET    | `/api/analytics/summary`   | Full analytics summary    |

**Response includes:** total, completed, pending, in_progress counts, completion %, priority/status breakdown, avg per day, tasks in last 7 days.

---

## 🔄 WebSocket Events

Connect to `ws://localhost:5001/tasks` namespace.

| Event (Client → Server) | Description              |
|--------------------------|--------------------------|
| `join_user_room`         | Join private user room   |
| `ping_server`            | Health check             |

| Event (Server → Client) | Description              |
|--------------------------|--------------------------|
| `connected`              | Connection confirmed      |
| `task_added`             | New task payload         |
| `task_updated`           | Updated task payload     |
| `task_deleted`           | Deleted task `{id}`      |
| `pong_server`            | Ping response            |

---

## 🧪 Tech Stack

| Layer        | Technology                        |
|--------------|-----------------------------------|
| Backend      | Python 3.10+, Flask 3.0           |
| Auth         | Flask-JWT-Extended (JWT tokens)   |
| Database     | PostgreSQL + SQLAlchemy ORM       |
| Analytics    | Pandas, NumPy                     |
| Real-time    | Flask-SocketIO + Socket.IO (v4)   |
| Frontend     | HTML5, CSS3 (dark dashboard)      |
| Server       | Eventlet (async WSGI)             |

---

## 📊 Evaluation Coverage

| Criteria              | Implementation                          |
|-----------------------|-----------------------------------------|
| Flask & REST APIs     | Full CRUD + auth endpoints              |
| PostgreSQL Integration| SQLAlchemy models, triggers, indexes    |
| Code Quality          | Blueprints, type hints, clean structure |
| Pandas & NumPy Usage  | analytics/routes.py — full stats        |
| WebSocket Feature     | Live task add/update/delete broadcasts  |
| Frontend UI           | Dark dashboard, responsive, modals      |

---

## 📹 Demo Video Checklist

1. Register a new user
2. Login and see the dashboard
3. Add tasks with different priorities
4. Edit and delete tasks
5. Toggle task completion
6. Open Analytics tab
7. Show WebSocket live updates (open two tabs)
