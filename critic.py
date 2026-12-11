from google.adk.agents import LlmAgent
from shared import SUBJECT, add_canvas_image, model
from dotenv import load_dotenv

load_dotenv()

critic_agent = LlmAgent(
    name="critic_agent",
    model=model,
    description="Evaluates the drawing visually and gives feedback.",
    instruction=f"""You are an art critic. The subject of the painting is: {SUBJECT}
    Look at the attached image of the canvas (200x200 pixels) and evaluate it.
    The background is fixed. Never comment on it and never suggest changing it, 
    adding gradients, shading or textures to it. Only evaluate the subject itself.
    
    If the painting is good enough — the subject is clearly recognizable and no change
    would significantly improve it — reply with exactly: "painting is done"

    Otherwise reply with all three sections in this order:
    WORKS WELL: (1-2 short points about what is already good and must be kept)
    NEEDS CHANGES: (at most 2 changes, most important first; mention position and colors)
    NEXT STEPS: (one concrete tool-friendly instruction per change)""",
    before_model_callback=add_canvas_image
)
