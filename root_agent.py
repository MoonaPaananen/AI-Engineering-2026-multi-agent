import os
from pathlib import Path
from google.adk import Event, Workflow
import painter
import critic
from shared import SUBJECT, add_canvas_image, exit_loop, model, CANVAS_PATH, OUT_DIR, MAX_ITERATIONS
from dotenv import load_dotenv

load_dotenv()

def finish():
    
    return Event(route="FINISH")

def save_round(callback_context):
    """Saves every round of Painter turn of the image as round_xxx-png"""
    n = callback_context.state.get("round", 0) + 1
    callback_context.state["round"] = n
    if os.path.exists(CANVAS_PATH):
        Path(OUT_DIR, f"round_{n:03d}.png").write_bytes(Path(CANVAS_PATH).read_bytes())
    return None

def router(context, node_input):
    rounds = context.state.get("round", 0)
    feedback = context.state.get("critic_feedback", "")
    if "STOP" in str(feedback) or rounds >= MAX_ITERATIONS:
        return Event(route="STOP")
    return Event(route="CONTINUE")

root_agent = Workflow(
    name="root_agent",
    edges=[("START", painter.painter_agent, save_round, critic.critic_agent, router),
           (router, {"CONTINUE": painter.painter_agent, "STOP" : finish}),],
)
