from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from datetime import datetime
from manager import ConnectionManager  # Import your new module

app = FastAPI()
manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    
    # Notify others that a new user joined
    await manager.broadcast({
        "user": "System",
        "content": f"User {client_id} joined the room",
        "time": datetime.now().strftime("%H:%M:%S")
    })

    try:
        while True:
            data = await websocket.receive_text()
            
            await manager.broadcast({
                "user": f"User {client_id}",
                "content": data,
                "time": datetime.now().strftime("%H:%M:%S")
            })
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast({
            "user": "System",
            "content": f"User {client_id} left the chat",
            "time": datetime.now().strftime("%H:%M:%S")
        })