from google.adk.agents import LlmAgent
import shared
import os

critic_agent = LlmAgent(
    name="critic_agent",
    model=shared.model,
    description="Evaluates the drawing visually and gives feedback.",
    instructions=f"""You are an art critic. The subjecct of the painting is: {shared.SUBJECT}
    Look at the attached image of the canvas (200x200 pixels) and evaluate it.
    Reply in this format:
    WORKS WELL: ...
    NEEDS CHANGES: ... (be specific: which element, where, which colors)
    NEXT STEPS: 2-4 concrete actions for the painter
    If the drawing clearly depicts the subject and further changes would give
    little improvement, call the exit_loop tool instead of giving feedback.""",
    tools=[exit_loop],
    output_key="critic_feedback",
    before_model_callback=shared.add_canvas_image
)