from pathlib import Path
from PIL import Image, ImageDraw
from google.adk.agents import LlmAgent
from dotenv import load_dotenv
from shared import OUT_DIR, SUBJECT, CANVAS_PATH, add_canvas_image, model

MAX_SHAPE_SIDE = 150
MAX_CIRCLE_RADIUS = 70
MAX_TOOL_CALLS = 40
load_dotenv()

def draw(action, message: str) -> dict:
    """Opens the canvas, runs action(drawer), saves the canvas and returns a result dict."""
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")
        action(ImageDraw.Draw(image))
        image.save(CANVAS_PATH)
        return {"status": "success", "message": message}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def draw_pixels(points: list[list[int]], color: str) -> dict:
    """Draws many individual pixels of the same color (stars, dots, texture).

    Args:
        points: List of [x, y] pixels, e.g. [[5, 5], [6, 5], [7, 6]].
        color: Hex color such as "#ffffff".
    """
    def action(d):
        d.point([tuple(p) for p in points], fill=color)
    return draw(action, "pixels DONE")


def draw_line(x1: int, y1: int, x2: int, y2: int, line_width: int, color: str) -> dict:
    """Draws a line on the canvas. Origin (0,0) is the top-left corner.

    Args:
        x1, y1: Start position of the line in pixels.
        x2, y2: End position of the line in pixels.
        line_width: Line thickness in pixels.
        color: Hex color such as "#ffffff".
    """
    def action(d):
        d.line((x1, y1, x2, y2), fill=color, width=line_width)
    return draw(action, "line DONE")

def draw_rectangle(x1: int, y1: int, x2: int, y2: int, line_width: int,
                   color: str, filled: bool = True) -> dict:
    """Draws a rectangle on the canvas. Origin (0,0) is the top-left corner.

    Args:
        x1, y1: Top-left corner in pixels.
        x2, y2: Bottom-right corner in pixels.
        line_width: Outline thickness (used when filled is False).
        color: Hex color such as "#ffffff".
        filled: Fill the rectangle if True, otherwise draw only the outline.
    """
    if abs(x2 - x1) > MAX_SHAPE_SIDE or abs(y2 - y1) > MAX_SHAPE_SIDE:
        return {"status": "error",
                "error_message": f"Rectangle too large. Max side is {MAX_SHAPE_SIDE}px. "
                                 "Split into smaller rectangles."}
    def action(d):
        if filled:
            d.rectangle([x1, y1, x2, y2], fill=color)
        else:
            d.rectangle([x1, y1, x2, y2], outline=color, width=line_width)
    return draw(action, "rectangle DONE")

def draw_circle(cx: int, cy: int, radius: int, line_width: int,
                color: str, filled: bool = True) -> dict:
    """Draws a circle with its center at (cx, cy). Origin (0,0) is the top-left corner.

    Args:
        cx, cy: Center of the circle in pixels.
        radius: Radius in pixels.
        line_width: Outline thickness (used when filled is False).
        color: Hex color such as "#ffffff".
        filled: Fill the circle if True, otherwise draw only the outline.
    """
    if radius > MAX_CIRCLE_RADIUS:
        return {"status": "error",
                "error_message": f"Radius {radius} exceeds maximum of {MAX_CIRCLE_RADIUS}px."}
    def action(d):
        box = [cx - radius, cy - radius, cx + radius, cy + radius]
        if filled:
            d.ellipse(box, fill=color)
        else:
            d.ellipse(box, outline=color, width=line_width)
    return draw(action, f"circle DONE at center ({cx},{cy}) radius {radius}")

def draw_polygon(points: list[list[int]], color: str, filled: bool = True) -> dict:
    """Draws a polygon (triangles, roofs, mountains, waves).

    Args:
        points: List of [x, y] corners, e.g. [[10, 10], [50, 10], [30, 40]].
        color: Hex color such as "#ffffff".
        filled: Fill the shape if True, otherwise only the outline.
    """
    pts = [tuple(p) for p in points]

    def action(d):
        if filled:
            d.polygon(pts, fill=color)
        else:
            d.polygon(pts, outline=color)
    return draw(action, "polygon DONE")
    
def save_round(callback_context):
    n = callback_context.state.get("round_count", 0) + 1
    callback_context.state["round_count"] = n
    if Path(CANVAS_PATH).exists():
        Path(OUT_DIR, f"round_{n:03d}.png").write_bytes(Path(CANVAS_PATH).read_bytes())

def reset_tool_count(callback_context):
    callback_context.state["painter_tool_calls"] = 0
    return None

def limit_tool_calls(tool, tool_args, tool_context):
    count = tool_context.state.get("painter_tool_calls", 0)
    if count >= MAX_TOOL_CALLS:
        return {"status": "error",
                "error_message": f"Maximum of {MAX_TOOL_CALLS} tool calls reached. "
                                 "Stop drawing and reply with one short sentence."}
    tool_context.state["painter_tool_calls"] = count + 1
    return None

painter_agent = LlmAgent(
    name="painter_agent",
    model=model,
    description="Draws and refines a 200x200 digital painting.",
    instruction=f"""You're a painter. Subject: {SUBJECT}
CANVAS: 200x200 px, origin (0,0) top-left, x right, y down. It already exists and you see it as an image after every tool call.

RULES
1. Never write plans or coordinate calculations. Call a drawing tool immediately.
2. Draw each element once; never repeat a call with the same arguments.
3. At most {MAX_TOOL_CALLS} tool calls per turn.
4. Never repaint the whole background or large areas of the picture.

FIRST ROUND: draw the main parts first (large shapes), then details.
LATER ROUNDS: apply the critic's changes in the given order.

FINAL REPLY: after your last tool call, one short sentence (max 15 words) listing only
elements whose tool call succeeded. Never claim anything that failed or was not attempted.
""",
    tools=[draw_pixels, draw_line, draw_rectangle,
           draw_circle, draw_polygon],
    before_model_callback=add_canvas_image,
    before_agent_callback=reset_tool_count,
    after_agent_callback=save_round,
    before_tool_callback=limit_tool_calls
)
