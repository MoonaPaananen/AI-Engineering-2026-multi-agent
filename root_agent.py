import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk import Event, Workflow
from painter import painter_agent
from critic import critic_agent
from shared import CANVAS_PATH, OUT_DIR, MAX_ITERATIONS

load_dotenv()

def finish(node_input: str, round_count: int = 0):
    print(f"Agent finished after {round_count} rounds.")
    return Event(message=f"Agent finished after {round_count} rounds.")

def save_round(node_input: str, round_count: int = 0):
    """Saves every round of Painter turn of the image as round_xxx-png."""
    n = round_count + 1
    if os.path.exists(CANVAS_PATH):
        Path(OUT_DIR, f"round_{n:03d}.png").write_bytes(Path(CANVAS_PATH).read_bytes())
    text = (node_input or "").strip()
    return Event(output=text, state={"round_count": n})

def router(node_input: str, round_count: int = 0):
    """Stops when the critic approves or the round limit is reached."""
    done = "painting is done" in node_input.lower()
    if done or round_count >= MAX_ITERATIONS:
        return Event(route="STOP", output=node_input)
    return Event(route="CONTINUE", output=node_input)

root_agent = Workflow(
    name="root_agent",
    edges=[("START", painter_agent, save_round, critic_agent, router), # produces node_inputs
           (router, {"CONTINUE": painter_agent, "STOP" : finish}),]
)
