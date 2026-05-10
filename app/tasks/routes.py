from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from app.tasks import tasks_bp
from app.models import db, Task, Subtask

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"pending", "in_progress", "completed"}


def _broadcast_update(event: str, task_data: dict) -> None:
    """Emit a SocketIO event to all connected clients."""
    from app import socketio
    socketio.emit(event, task_data, namespace="/tasks")


# ── GET ALL TASKS ─────────────────────────────────────────────────────────────
@tasks_bp.route("/", methods=["GET"])
@jwt_required()
def get_tasks():
    user_id = int(get_jwt_identity())

    priority = request.args.get("priority")
    status = request.args.get("status")
    category = request.args.get("category")
    search = request.args.get("search")

    query = Task.query.filter_by(user_id=user_id)

    if priority and priority in VALID_PRIORITIES:
        query = query.filter_by(priority=priority)
    if status and status in VALID_STATUSES:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(db.or_(Task.title.ilike(search_pattern), Task.description.ilike(search_pattern)))

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks], "count": len(tasks)}), 200


# ── GET SINGLE TASK ───────────────────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>", methods=["GET"])
@jwt_required()
def get_task(task_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()
    return jsonify({"task": task.to_dict()}), 200


# ── ADD TASK ──────────────────────────────────────────────────────────────────
@tasks_bp.route("/", methods=["POST"])
@jwt_required()
def add_task():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    priority = data.get("priority", "medium").lower()
    status = data.get("status", "pending").lower()
    category = data.get("category", "General").strip() or "General"
    
    due_date_str = data.get("due_date")
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00')).replace(tzinfo=None)
        except ValueError:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            except ValueError:
                pass

    if priority not in VALID_PRIORITIES:
        return jsonify({"error": f"priority must be one of {VALID_PRIORITIES}"}), 400
    if status not in VALID_STATUSES:
        return jsonify({"error": f"status must be one of {VALID_STATUSES}"}), 400

    task = Task(
        title=title,
        description=data.get("description", ""),
        priority=priority,
        status=status,
        due_date=due_date,
        category=category,
        user_id=user_id,
    )
    db.session.add(task)
    db.session.commit()

    _broadcast_update("task_added", task.to_dict())

    return jsonify({"message": "Task created", "task": task.to_dict()}), 201


# ── UPDATE TASK ───────────────────────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()

    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "title cannot be empty"}), 400
        task.title = title

    if "description" in data:
        task.description = data["description"]

    if "priority" in data:
        if data["priority"] not in VALID_PRIORITIES:
            return jsonify({"error": f"priority must be one of {VALID_PRIORITIES}"}), 400
        task.priority = data["priority"]

    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            return jsonify({"error": f"status must be one of {VALID_STATUSES}"}), 400
        task.status = data["status"]

    if "category" in data:
        task.category = data["category"].strip() or "General"

    if "due_date" in data:
        due_date_str = data["due_date"]
        if due_date_str:
            try:
                task.due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00')).replace(tzinfo=None)
            except ValueError:
                try:
                    task.due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
                except ValueError:
                    pass
        else:
            task.due_date = None

    task.updated_at = datetime.utcnow()
    db.session.commit()

    _broadcast_update("task_updated", task.to_dict())

    return jsonify({"message": "Task updated", "task": task.to_dict()}), 200


# ── DELETE TASK ───────────────────────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()

    task_data = task.to_dict()
    db.session.delete(task)
    db.session.commit()

    _broadcast_update("task_deleted", {"id": task_id})

    return jsonify({"message": "Task deleted", "task": task_data}), 200

# ── SUBTASKS ──────────────────────────────────────────────────────────────────
@tasks_bp.route("/<int:task_id>/subtasks", methods=["POST"])
@jwt_required()
def add_subtask(task_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()

    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "Subtask title is required"}), 400

    subtask = Subtask(title=data["title"].strip(), task_id=task.id)
    db.session.add(subtask)
    task.updated_at = datetime.utcnow()
    db.session.commit()

    _broadcast_update("task_updated", task.to_dict())
    return jsonify({"message": "Subtask added", "task": task.to_dict()}), 201

@tasks_bp.route("/<int:task_id>/subtasks/<int:subtask_id>", methods=["PUT"])
@jwt_required()
def update_subtask(task_id: int, subtask_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()
    subtask = Subtask.query.filter_by(id=subtask_id, task_id=task.id).first_or_404()

    data = request.get_json()
    if "is_completed" in data:
        subtask.is_completed = bool(data["is_completed"])
    if "title" in data and data["title"].strip():
        subtask.title = data["title"].strip()

    task.updated_at = datetime.utcnow()
    db.session.commit()

    _broadcast_update("task_updated", task.to_dict())
    return jsonify({"message": "Subtask updated", "task": task.to_dict()}), 200

@tasks_bp.route("/<int:task_id>/subtasks/<int:subtask_id>", methods=["DELETE"])
@jwt_required()
def delete_subtask(task_id: int, subtask_id: int):
    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()
    subtask = Subtask.query.filter_by(id=subtask_id, task_id=task.id).first_or_404()

    db.session.delete(subtask)
    task.updated_at = datetime.utcnow()
    db.session.commit()

    _broadcast_update("task_updated", task.to_dict())
    return jsonify({"message": "Subtask deleted", "task": task.to_dict()}), 200
