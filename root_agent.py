from pathlib import Path
from dotenv import load_dotenv
from google.adk import Event, Workflow
from painter import painter_agent
from critic import critic_agent
from shared import CANVAS_PATH, OUT_DIR, MAX_ITERATIONS, BACKGROUND, SUBJECT
from PIL import Image

load_dotenv()

def init_canvas(node_input: str):
    """Runs once at the start: creates the canvas with a fixed background."""
    out_path = Path(OUT_DIR)
    if out_path.exists():
        for item in out_path.iterdir():
            item.unlink()
        out_path.rmdir()
    out_path.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (200, 200), BACKGROUND).save(CANVAS_PATH)
    return Event(output=f"The canvas is ready. Paint this subject: {SUBJECT}.")

def finish(node_input: str, round_count: int = 0):
    print(f"Agent finished after {round_count} rounds.")
    return Event(message=f"Agent finished after {round_count} rounds.")

def save_round(node_input: str, round_count: int = 0):
    """Saves every round of Painter turn of the image as round_xxx-png."""
    n = round_count + 1
    if Path(CANVAS_PATH).exists():
        Path(OUT_DIR, f"round_{n:03d}.png").write_bytes(Path(CANVAS_PATH).read_bytes())
    return Event(output="The painter has updated the canvas. Please review it.",
                 state={"round_count": n})

def router(node_input: str, round_count: int = 0):
    """Stops when the critic approves or the round limit is reached."""
    done = "painting is done" in node_input.lower()
    if done or round_count >= MAX_ITERATIONS:
        return Event(route="STOP", output=node_input)
    return Event(route="CONTINUE", output=node_input)

root_agent = Workflow(
    name="root_agent",
    edges=[("START", init_canvas, painter_agent, save_round, critic_agent, router), # produces node_inputs
           (router, {"CONTINUE": painter_agent, "STOP" : finish}),]
)
