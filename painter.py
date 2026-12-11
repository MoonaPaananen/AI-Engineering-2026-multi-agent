import os
from PIL import Image, ImageDraw
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import Agent, LlmAgent
from dotenv import load_dotenv
from shared import OUT_DIR, SUBJECT, CANVAS_PATH, add_canvas_image, model
from pathlib import Path

load_dotenv()

def create_canvas(background_color: str) -> dict:
    """Creates a new 200x200 pixel canvas, replacing any existing one.

    Args:
        background_color: Hex color such as "#ffffff".
    """
    try:
        Image.new("RGB", (200, 200), color=background_color).save(CANVAS_PATH)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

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
        return {"status": "success", "message": "Pixels DONE"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_line(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str) -> dict:
    """Draws a line on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Start position of the line in pixels.
        x2, y2: End position of the line in pixels.
        color: Hex color such as "#ffffff".
    """
    try: 
        image = Image.open(CANVAS_PATH).convert("RGB") # might work without but ensures colors to load as RGB
        draw = ImageDraw.Draw(image)
        draw.line((x1, y1, x2, y2), fill=color, width=line_width)
        image.save(CANVAS_PATH)
        return {"status" : "success", "message" : "line DONE"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_rectangle(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str, filled: bool = True) -> dict:
    """Draws a rectangle on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Top-left corner in pixels.
        x2, y2: Bottom-right corner in pixels.
        color: Hex color such as "#ffffff".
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
        return {"status": "success", "message" : "rectangle DONE"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_circle(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str, filled: bool = True) -> dict:
    """Draws a circle or an ellipse on the canvas. Origin (0,0) is the top-left corner.
    
    Args: 
        x1, y1: Top-left position in pixels.
        x2, y2: Bottom-right postion in pixels.
        color: Hex color such as "#ffffff".
        filled: Fill the circle if True, otherwise draw only the outline.
        line_width: Outline thickness (used when filled is False).
    """
    try: 
        image = Image.open(CANVAS_PATH).convert("RGB") # might work without but ensures colors to load as RGB
        draw = ImageDraw.Draw(image)
        if filled:
            draw.ellipse([x1, y1, x2, y2], fill=color)
        else: 
            draw.ellipse([x1, y1, x2, y2], outline=color, width=line_width)
        image.save(CANVAS_PATH)
        return {"status": "success", "message" : "circle DONE"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_polygon(points: list[list[int]], color: str, filled: bool = True) -> dict:
    """Draws a polygon (triangles, roofs, mountains, waves).

    Args:
        points: List of [x, y] corners, e.g. [[10, 10], [50, 10], [30, 40]].
        color: Hex color such as "#ffffff".
        filled: Fill the shape if True, otherwise only the outline.
    """
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")
        pts = [tuple(p) for p in points]
        draw = ImageDraw.Draw(image)
        if filled:
            draw.polygon(pts, fill=color)
        else:
            draw.polygon(pts, outline=color)
        image.save(CANVAS_PATH)
        return {"status": "success", "message" : "polygon DONE"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


painter_agent = LlmAgent(
    name="painter_agent",
    model=model,
    description="Draws and refines a 200x200 digital painting.",
    instruction=f"""Your a painter  Subject: {SUBJECT}
You draw on a 200x200 pixel canvas with the drawing tools. Origin (0,0) is the
top-left corner and the image attached to each request.

If the canvas does not exist yet, call create_canvas first. Then draw the
whole scene with draw_shapes: large shapes first (sky, sea, ground), then details.

If you received feedback, do NOT call create_canvas.
Apply ONLY the changes the feedback asks for. Never repaint the background or
fill large areas over existing objects.

Use at most 3 tool calls per turn.
""",
    tools=[create_canvas, draw_pixels, draw_line, draw_rectangle,
           draw_circle, draw_polygon],
    before_model_callback=add_canvas_image
)
