import os
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from src.config import HOST, PORT, OUTPUT_DIR
from src.models import RenderRequest, RenderResponse, StatusResponse
from src.renderer import render_manim_scene
from src.tasks import task_store, schedule_cleanup, cleanup_worker

app = FastAPI(title="Gen-Manim API (Docker Edition)")

# Mount static files
app.mount("/artifacts", StaticFiles(directory=str(OUTPUT_DIR)), name="artifacts")

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(cleanup_worker())

@app.post("/render", response_model=RenderResponse)
async def submit_render(req: RenderRequest, background_tasks: BackgroundTasks):
    task_id = f"task_{len(task_store) + 1}"
    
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
