import os
import sqlite3
import asyncio
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from src.config import HOST, PORT, OUTPUT_DIR
from src.models import RenderRequest, RenderResponse, StatusResponse
from src.renderer import render_manim_scene
from src.tasks import task_store, schedule_cleanup, cleanup_worker

app = FastAPI(title="Gen-Manim API (Docker Edition)")

# Database setup for persistent counter
DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DATA_DIR / "data.db"

def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS counters (id INTEGER PRIMARY KEY, count INTEGER)''')
    c.execute('INSERT OR IGNORE INTO counters (id, count) VALUES (1, 0)')
    conn.commit()
    conn.close()

def get_and_increment_count():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE counters SET count = count + 1 WHERE id = 1')
    c.execute('SELECT count FROM counters WHERE id = 1')
    count = c.fetchone()[0]
    conn.commit()
    conn.close()
    return count

# Mount static files
app.mount("/artifacts", StaticFiles(directory=str(OUTPUT_DIR)), name="artifacts")

@app.on_event("startup")
async def startup_event():
    init_db()
    print(f"📊 Counter database initialized at {DB_PATH}")
    asyncio.create_task(cleanup_worker())

@app.post("/render", response_model=RenderResponse)
async def submit_render(req: RenderRequest, background_tasks: BackgroundTasks):
    current_count = get_and_increment_count()
    task_id = f"task_{current_count}"
    
    print(f"✨ This is the {current_count}th generation request.")

    task_store[task_id] = {
        "status": "processing",
        "path": None,
        "progress": 0
    }

    async def run_render():
        try:
            result = await render_manim_scene(req.code, task_id, req.format)
            task_store[task_id].update(result)
            if result["status"] == "completed":
                task_store[task_id]["progress"] = 100
        except Exception as e:
            task_store[task_id].update({"status": "failed", "error": str(e)})

    background_tasks.add_task(run_render)

    return RenderResponse(
        task_id=task_id,
        status="processing",
        message="Rendering started via Docker."
    )

@app.get("/status/{task_id}", response_model=StatusResponse)
async def get_status(task_id: str):
    if task_id not in task_store:
        raise HTTPException(status_code=404, detail="Task not found")
    
    info = task_store[task_id]
    # Extract filename from path for URL
    filename = os.path.basename(info["path"]) if info.get("path") else f"{task_id}.mp4"
    url = f"/artifacts/{filename}" if info["status"] == "completed" else None
    
    return StatusResponse(
        task_id=task_id,
        status=info["status"],
        progress=info.get("progress"),
        error=info.get("error"),
        url=url
    )

@app.post("/mark_as_sent/{task_id}")
async def mark_as_sent(task_id: str):
    if task_id not in task_store:
        raise HTTPException(status_code=404, detail="Task not found")
    
    await schedule_cleanup(task_id)
    return {"message": "Marked for deletion."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)
