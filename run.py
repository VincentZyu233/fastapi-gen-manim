import argparse
import uvicorn
from src.config import HOST, PORT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Start Gen-Manim FastAPI Server")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    args = parser.parse_args()

    print(f"🚀 Starting Gen-Manim API at http://{HOST}:{PORT}")
    if args.reload:
        print("🔄 Auto-reload is enabled.")
    
    uvicorn.run("src.main:app", host=HOST, port=PORT, reload=args.reload)
