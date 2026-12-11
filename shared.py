import io
import os
from pathlib import Path
from dotenv import load_dotenv
from google.genai import types
from google.adk.models.lite_llm import LiteLlm
from PIL import Image, ImageDraw

load_dotenv()

OUT_DIR = "output"
SCENE_LOG = os.path.join(OUT_DIR, "scene_log.txt")
CANVAS_PATH = str(Path(OUT_DIR) / "canvas.png")
SUBJECT = "A space rocket in space, with the Earth visible far away in the background."
MAX_ITERATIONS = 30
Path(OUT_DIR).mkdir(parents=True, exist_ok=True)

model = LiteLlm(
    model=os.environ["MODEL_ID"],
    api_base=os.environ["LEHMUS_API_URL"],
    api_key=os.environ["LEHMUS_API_KEY"],
)

def add_canvas_image(callback_context, llm_request):
    """Attaches the current canvas image to every model request."""
    if not Path(CANVAS_PATH).exists():
        return None
    with open(CANVAS_PATH, "rb") as f:
        data = f.read()
    llm_request.contents.append(types.Content(role="user", parts=[
        types.Part(text="Current state of the canvas:"),
        types.Part.from_bytes(data=data, mime_type="image/png"),
    ]))
    return None
