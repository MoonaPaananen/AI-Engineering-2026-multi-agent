from PIL import Image, ImageDraw
from google.adk.agents import LlmAgent
from dotenv import load_dotenv
from shared import BACKGROUND, SUBJECT, CANVAS_PATH, add_canvas_image, model

load_dotenv()

def draw(action, message: str) -> dict:
    """Opens the canvas, runs action(drawer), saves the canvas and returns a result dict."""
    try:
        image = Image.open(CANVAS_PATH).convert("RGB")   # always RGB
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
    
MAX_TOOL_CALLS = 40

def reset_tool_count(callback_context):
    callback_context.state["painter_tool_calls"] = 0
    return None

def limit_tool_calls(tool, tool_args, tool_context):
    count = tool_context.state.get("painter_tool_calls", 0)
    if count >= MAX_TOOL_CALLS:
        return {
            "status": "error",
            "error_message": f"Maximum of {MAX_TOOL_CALLS} tool calls reached. "
                             "Stop drawing and reply with one short sentence "
                             "listing only what was drawn successfully.",
        }
    tool_context.state["painter_tool_calls"] = count + 1
    return None

painter_agent = LlmAgent(
    name="painter_agent",
    model=model,
    description="Draws and refines a 200x200 digital painting.",
    instruction=f"""You're a painter. Subject: {SUBJECT}
You draw on a 200x200 pixel canvas with the drawing tools. Origin (0,0) is the
top-left corner. You can see the current canvas in the attached image, and you
get a new image after every tool call.

IMPORTANT: Do NOT write plans, reasoning or coordinate calculations in your
reply. Respond to every request by calling a drawing tool immediately.

Draw large shapes first (background, ground, main objects), then details.
Draw each element ONCE and never repeat a call with the same arguments.
Use at most {MAX_TOOL_CALLS} tool calls per turn.

If you received feedback from the critic, apply the requested changes in the
order given, most important first.
To MOVE or REPLACE a shape: first cover the old shape with a filled shape in the
background color ("{BACKGROUND}"), then draw the corrected shape in its new position.
Never repaint the entire background or fill large areas over existing objects.

When you are done, reply with ONE short sentence (max 15 words). List only
elements whose tool call returned success. Never claim to have drawn something
that failed or was not attempted.
""",
    tools=[draw_pixels, draw_line, draw_rectangle,
           draw_circle, draw_polygon],
    before_model_callback=add_canvas_image,
    before_agent_callback=reset_tool_count,
    before_tool_callback=limit_tool_calls
)
