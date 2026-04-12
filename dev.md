## wsl
```bash
wsl
uv venv --python 3.13
# requirements on debian13 wsl:
sudo apt update
sudo apt install -y libpango1.0-dev libcairo2-dev pkg-config ffmpeg python3-dev python3.13-dev build-essential
uv pip install -r ./requirements.txt --no-cache
uv run python ./run.py
```