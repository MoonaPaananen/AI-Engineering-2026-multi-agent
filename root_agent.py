from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LoopAgent
from painter import painter_agent
from critic import critic_agent
from shared import CANVAS_PATH, OUT_DIR, MAX_ITERATIONS
from PIL import Image

load_dotenv()

def init_canvas():
    out_path = Path(OUT_DIR)
    if out_path.exists():
        for item in out_path.iterdir():
            item.unlink()
        out_path.rmdir()
    out_path.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (200, 200), "white").save(CANVAS_PATH)

root_agent = LoopAgent(
    name="root_agent",
    sub_agents=[painter_agent, critic_agent],
    max_iterations=MAX_ITERATIONS,
)
