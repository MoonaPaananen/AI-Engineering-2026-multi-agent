# Painter/Critic Agent with Google ADK

A multimodal multi-agent system built with Google's Agent Development Kit (ADK).
Two agents collaborate iteratively to produce a 200x200 digital drawing.

- **Painter** draws on the canvas with drawing tools and improves the picture
  using the Critic's feedback.
- **Critic** looks at the rendered image (it receives the actual PNG, not a text
  description), gives structured feedback and decides when the painting is done.

The subject is set in `agents/painter_critic/shared.py`:

```python
SUBJECT = "A space rocket in space, with the Earth visible far away in the background."
```

## Round structure

One round is exactly two steps: (1) the Painter draws or refines the canvas,
(2) the Critic reviews the image and either gives feedback or stops the process.
The run ends when the Critic calls the `exit_loop` tool or after 30 rounds,
whichever comes first.

The rounds are orchestrated with ADK's `LoopAgent`:

```
LoopAgent (max_iterations=30)
 ├─ painter_agent   draws with tools, round image saved after its turn
 └─ critic_agent    writes feedback (output_key) or calls exit_loop
```

- The canvas is created once in code before the loop (fixed background colour).
- After each Painter turn, `output/round_NNN.png` is saved.
- The Critic's feedback is stored in session state (`critic_feedback`) and read by the Painter.
- `LoopAgent` prints a deprecation warning in ADK 2.14.1; it is allowed in this assignment.

### Painter tools

`draw_pixels`, `draw_line`, `draw_rectangle`, `draw_circle`, `draw_polygon`

A `before_model_callback` attaches the current `canvas.png` as an image to every
model request of both agents, so the Critic judges the actual picture.

## Output

`main.py` runs the loop with one `run_async` call and writes `conversation_log.txt`
(Painter tool calls, Painter and Critic messages).

- `output/round_001.png`, `round_002.png`, ... one image per round
- `output/canvas.png` current and final version of the painting

## Installation and use

Requires Python 3.11 or newer. The Lehmus API is only reachable from the
University network or via VPN.

```bash
git clone https://github.com/MoonaPaananen/AI-Engineering-2026-multi-agent.git
cd AI-Engineering-2026-multi-agent
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
LEHMUS_API_KEY=your-key
LEHMUS_API_URL=https://...
MODEL_ID=openai/your-model-id
```

Run:

```bash
python main.py
```

## Observations

**Went well**
- The Critic gave concrete feedback based on the image, and the Painter applied it
  in the next round (for example adding details the Critic pointed out as missing).
- The agents collaborate through the loop without any manual orchestration code.

**Went wrong**
- *Repainting:* the Painter sometimes recreated the whole canvas or painted large
  shapes over the existing picture, e.g. when the Critic asked for a background
  gradient. Fixed by creating the background in code and not giving the Painter a
  tool for creating a canvas.
- *Repetition loop:* the Painter once called the same tool with identical
  arguments dozens of times. Fixed with a per-turn tool-call limit.
- *Misplaced details:* small details landed a few pixels off and corrections piled up as extra shapes.