from google.adk.agents import LlmAgent
from google.adk.tools import exit_loop
from shared import SUBJECT, add_canvas_image, model
from dotenv import load_dotenv

load_dotenv()

critic_agent = LlmAgent(
    name="critic_agent",
    model=model,
    description="Evaluates the drawing visually and gives feedback.",
    instruction=f"""You are an art critic. The subject of the painting is: {SUBJECT}
    Look at the attached image of the canvas (200x200 pixels) and evaluate it.
The background is fixed. Never comment on it and never suggest changing it.
Only evaluate the subject itself.

When the painting looks good, with the rocket body, nose cone, fins and exhaust
flame all clearly visible and correctly shaped, AND it also has details such as a
window, stripes or shading on the rocket, a two-colored flame, and several stars,
call exit_loop to stop. Do not stop while these details are missing.

Otherwise reply with all three sections in this order:
WORKS WELL: (1-2 short points about what is already good and must be kept)
NEEDS CHANGES: (at most 3 changes, most important first; mention position and colors)
NEXT STEPS: (one concrete tool-friendly instruction per change)""",
    tools=[exit_loop],
    before_model_callback=add_canvas_image
)
