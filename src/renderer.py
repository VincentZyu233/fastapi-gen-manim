import os
import subprocess
import uuid
from pathlib import Path
from src.config import OUTPUT_DIR, DOCKER_IMAGE, DOCKER_QUALITY

async def render_manim_scene(code: str, task_id: str, fmt: str = "gif") -> dict:
    """
    Renders Manim code using Docker container and copies the result out.
    """
    code = code.strip().strip('"').strip("'")
    
    # Create a temporary directory for this task inside the project
    work_dir = OUTPUT_DIR / f"work_{task_id}"
    os.makedirs(work_dir, exist_ok=True)
    
    script_name = f"{task_id}.py"
    output_ext = fmt if fmt in ["gif", "png"] else "mp4"
    output_filename = f"{task_id}.{output_ext}"
    script_path = work_dir / script_name
    
    # Write the user's code
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(code)

    container_name = f"manim_render_{task_id}"
    
    try:
        # 1. Run the container in detached mode
        format_flag = f"--format={fmt}" if fmt != "mp4" else ""
        run_cmd = [
            "docker", "run", "-d", "--name", container_name,
            "--user", "root",
            "-v", f"{work_dir}:/manim",
            DOCKER_IMAGE,
            "manim", DOCKER_QUALITY,
            script_name,
            format_flag,
            "-o", output_filename
        ]
        
        proc = subprocess.run(run_cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode != 0:
            return {"status": "failed", "error": f"Docker start failed: {proc.stderr}"}

        # 2. Wait for the container to finish
        wait_cmd = ["docker", "wait", container_name]
        subprocess.run(wait_cmd, capture_output=True, timeout=180)

        # 3. Check exit code
        inspect_cmd = ["docker", "inspect", container_name, "--format={{.State.ExitCode}}"]
        res = subprocess.run(inspect_cmd, capture_output=True, text=True)
        if res.stdout.strip() != "0":
            logs_cmd = ["docker", "logs", container_name]
            logs = subprocess.run(logs_cmd, capture_output=True, text=True).stderr
            return {"status": "failed", "error": logs}

        # 4. Find the generated file
        final_path = work_dir / "media" / "videos" / script_name / "480p15" / output_filename
        
        # Fallback: search recursively
        if not final_path.exists():
            media_files = list(work_dir.rglob(f"*.{output_ext}"))
            if media_files:
                final_path = media_files[0]
            else:
                return {"status": "failed", "error": f"No {fmt} generated inside container."}

        # 5. Move to final output location
        dest_path = OUTPUT_DIR / output_filename
        os.replace(final_path, dest_path)
        
        return {"status": "completed", "path": str(dest_path)}

    except Exception as e:
        return {"status": "failed", "error": str(e)}
    finally:
        # Cleanup container and work dir
        subprocess.run(["docker", "rm", container_name], capture_output=True)
        import shutil
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir, ignore_errors=True)
