from google.adk.agents import LlmAgent
from shared import SUBJECT, add_canvas_image, exit_loop, model
import os
from dotenv import load_dotenv

load_dotenv()

critic_agent = LlmAgent(
    name="critic_agent",
    model=model,
    description="Evaluates the drawing visually and gives feedback.",
    instruction=f"""You are an art critic. The subjecct of the painting is: {SUBJECT}
    Look at the attached image of the canvas (200x200 pixels) and evaluate it.
    Reply in this format:
    WORKS WELL: ...
    NEEDS CHANGES: ... (be specific: which element, where, which colors)
    NEXT STEPS: 2-4 concrete actions for the painter
    If the drawing clearly depicts the subject and further changes would give
    little improvement, call the exit_loop tool instead of giving feedback.""",
    tools=[exit_loop],
    output_key="critic_feedback",
    before_model_callback=add_canvas_image
)
