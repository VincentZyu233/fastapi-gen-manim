import asyncio
import os
from datetime import datetime, timedelta
from src.config import ARTIFACT_RETENTION_MINUTES

# In-memory storage for task states
task_store = {}

async def schedule_cleanup(task_id: str):
    """Mark a task for deletion after retention period."""
    if task_id in task_store:
        expire_at = datetime.now() + timedelta(minutes=ARTIFACT_RETENTION_MINUTES)
        task_store[task_id]["expire_at"] = expire_at
        task_store[task_id]["status"] = "pending_deletion"

async def cleanup_worker():
    """Background worker that deletes expired files."""
    while True:
        now = datetime.now()
        expired_ids = []
        
        for tid, info in task_store.items():
            if info.get("expire_at") and now > info["expire_at"]:
                expired_ids.append(tid)

        for tid in expired_ids:
            path = task_store[tid].get("path")
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                    print(f"[Cleanup] Deleted: {path}")
                except Exception as e:
                    print(f"[Cleanup] Failed to delete {path}: {e}")
            del task_store[tid]
            
        await asyncio.sleep(60)
