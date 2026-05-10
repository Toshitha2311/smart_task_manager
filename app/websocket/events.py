from flask_socketio import emit, join_room, leave_room


def register_events(socketio):
    """Register all SocketIO event handlers."""

    @socketio.on("connect", namespace="/tasks")
    def handle_connect():
        emit("connected", {"message": "WebSocket connected. Listening for real-time task updates."})

    @socketio.on("disconnect", namespace="/tasks")
    def handle_disconnect():
        print("Client disconnected from /tasks namespace")

    @socketio.on("join_user_room", namespace="/tasks")
    def handle_join(data):
        user_id = data.get("user_id")
        if user_id:
            join_room(f"user_{user_id}")
            emit("room_joined", {"room": f"user_{user_id}"})

    @socketio.on("leave_user_room", namespace="/tasks")
    def handle_leave(data):
        user_id = data.get("user_id")
        if user_id:
            leave_room(f"user_{user_id}")

    @socketio.on("ping_server", namespace="/tasks")
    def handle_ping():
        emit("pong_server", {"message": "Server is alive"})
