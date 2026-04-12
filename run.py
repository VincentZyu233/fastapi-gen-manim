import uvicorn
from src.config import HOST, PORT

if __name__ == "__main__":
    print(f"🚀 Starting Gen-Manim API at http://{HOST}:{PORT}")
    uvicorn.run("src.main:app", host=HOST, port=PORT, reload=True)
