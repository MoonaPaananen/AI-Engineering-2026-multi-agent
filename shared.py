import os
from google.adk import Event
from google.genai import types
from google.adk.models.lite_llm import LiteLlm

SUBJECT= "Cat"
MAX_ITERATIONS = 30
CANVAS_PATH = ""

model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)

def exit_loop():
    return 

def add_canvas_image():
    """Appends the current canvas as an image part to every model request."""
    if not os.path.exists(CANVAS_PATH):
        return None
    with open(CANVAS_PATH, "rb") as f:
        image_data = f.read()
        image_part = types.Part(
            inline_data = types.Blob(
                data_type = "image/png",
                data = image_data
            )
        )
