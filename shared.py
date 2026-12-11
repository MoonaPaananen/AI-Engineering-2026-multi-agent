import os
from dotenv import load_dotenv
from google.genai import types
from google.adk.models.lite_llm import LiteLlm
from google.adk import Event, Workflow

load_dotenv()

OUT_DIR = "output"
CANVAS_PATH = os.path.join(OUT_DIR, "canvas.png")
SUBJECT = "A space rocket in space, with the Earth visible far away in the background."
MAX_ITERATIONS = 10
os.makedirs(OUT_DIR, exist_ok=True)

model = LiteLlm(
    model=os.environ["MODEL_ID"],
    api_base=os.environ["LEHMUS_API_URL"],
    api_key=os.environ["LEHMUS_API_KEY"],
)

def add_canvas_image(callback_context, llm_request):
    """Attaches the current canvas image to every model request."""
    if not os.path.exists(CANVAS_PATH):
        return None
    with open(CANVAS_PATH, "rb") as f:
        data = f.read()
    llm_request.contents.append(types.Content(role="user", parts=[
        types.Part(text="Current state of the canvas:"),
        types.Part.from_bytes(data=data, mime_type="image/png"),
    ]))
    return None
