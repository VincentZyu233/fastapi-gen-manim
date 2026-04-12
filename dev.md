## wsl
```bash
wsl

docker pull manimcommunity/manim:latest

uv venv --python 3.13

uv pip install fastapi uvicorn pydantic pyyaml
uv pip freeze > ./requirements.txt

uv pip install -r ./requirements.txt
uv run python ./run.py
```