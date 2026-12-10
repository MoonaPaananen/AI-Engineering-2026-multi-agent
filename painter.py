import os
from PIL import Image, ImageDraw
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import Agent, LlmAgent
from dotenv import load_dotenv

load_dotenv()
model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)

CANVAS_PATH = ""
SUBJECT = "Cat"

def create_canvas(backgorund_col: str) -> str:
    """Canvas size is always 200 x 200 pixels."""
    image = Image.new("RGB", (200,200), color=backgorund_col)  ##(round_001.png, round_002.png, round_003.png, etc.)
    global CANVAS_PATH 
    CANVAS_PATH = "canvas.png"
    image.save("canvas.png")
    return "canvas.png"

def save_round(callback_context):
    """Saves every round of Painter turn of the image as round_xxx-png"""
    n = callback_context.state.get("round", 0) + 1
    callback_context.state["round"] = n
    if os.path.exists(CANVAS_PATH):
        shutil.copy(CANVAS_PATH, os.path.join(OUT_DIR, f"round_{n:03d}.png"))
    return None

def draw_pixels(points: list[list[int]], color: str) -> dict:
    """Draws many individual pixels of the same color.
        
    Args:
        points: List of [x, y] pixels
        color: Hex color such as "#ffffff".
    """
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")
        draw = ImageDraw.Draw(image)
        for x, y in points:
            draw.point((x, y), fill=color)
        image.save(CANVAS_PATH)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_line(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str) -> dict:
    """Draws a line on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Start position of the line in pixels.
        x2, y2: End position of the line in pixels.
        color: Hex code of the color.
    """
    try: 
        image = Image.open(CANVAS_PATH).convert("RGB") # might work without but ensures colors to load as RGB
        draw = ImageDraw.Draw(image)
        draw.line((x1, y1, x2, y2), fill=color, width=line_width)
        image.save(CANVAS_PATH)
        return {"status" : "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_rectangle(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str, filled: bool = True) -> dict:
    """Draws a rectangle on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Top-left corner in pixels.
        x2, y2: Bottom-right corner in pixels.
        color: Hex color such as "#ff8800".
        filled: Fill the rectangle if True, otherwise draw only the outline.
    """
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")
        draw = ImageDraw.Draw(image)
        if filled:
            draw.rectangle([x1, y1, x2, y2], fill=color)
        else:
            draw.rectangle([x1, y1, x2, y2], outline=color)
        image.save(CANVAS_PATH)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


def draw_circle(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str, filled: bool = True) -> dict:
    """Draws a circle or an ellipse on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Top-left position in pixels.
        x2, y2: Bottom-right postion in pixels.
        color: Hex color such as "#ff8800".
        filled: Fill the circle if True, otherwise draw only the outline.
    """
    try: 
        image = Image.open(CANVAS_PATH).convert("RGB") # might work without but ensures colors to load as RGB
        draw = ImageDraw.Draw(image)
        if filled:
            draw.ellipse([x1, y1, x2, y2], fill=color)
        else: 
            draw.rectangle([x1, y1, x2, y2], outline=color, width=line_width)
        image.save(CANVAS_PATH)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_polygon(points: list[list[int]], color: str, filled: bool = True) -> dict:
    """Draws a polygon (triangles, roofs, mountains, waves).

    Args:
        points: List of [x, y] corners, e.g. [[10, 10], [50, 10], [30, 40]].
        color: Hex color such as "#ff8800".
        filled: Fill the shape if True, otherwise only the outline.
    """
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")
        draw = ImageDraw.Draw(image)
        for x, y in points:
            draw.point((x, y), fill=color)
        image.save(CANVAS_PATH)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


painter_agent = LlmAgent(
    name="painter_agent",
    model=model,
    description="Creates a 200x200 digital painting.",
    instruction=f"""Your a painter  Subject: {SUBJECT}
You draw on a 200x200 pixel canvas with the drawing tools. Origin (0,0) is the
top-left corner and the image attached to each request.

You must use the feedback to iteratively improve the artwork.
""",
    tools=[create_canvas, draw_pixels, draw_line, draw_rectangle,
           draw_circle, draw_polygon, save_round],
)

root_agent = painter_agent