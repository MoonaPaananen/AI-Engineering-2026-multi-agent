Initialising
```
python3 -m venv .venv
.venv/scripts/activate
pip install "google-adk==2.14.1" "litellm==1.109.1"
```
Run 

Agent 1: Painter
- The Painter agent produces or modifies a digital drawing on a canvas. It should call tools for drawing pixels on the canvas.
- The Painter creates its drawing based on a given prompt or subject (you choose the subject).
- In subsequent rounds, the Painter receives the Critic's feedback and modifies the drawing accordingly. The Painter must use the feedback to iteratively improve the artwork.
- The drawing must be an actual image file (PNG or similar).

Agent 2: Critic
- The Critic agent receives the image produced by the Painter and evaluates it. Since the model is multimodal, the Critic must receive the actual image (not just a textual description) in its input so it can visually assess the drawing.
- The Critic provides structured, actionable feedback: what works well, what should be changed, and specific suggestions for the next iteration.
- The Critic's feedback is passed back to the Painter for the next round.

Round Structure
One round consists of exactly two steps: (1) the Painter produces/updates the drawing, and (2) the Critic reviews the image and provides either feedback or stops the drawing process. Your system must support running multiple rounds. Each round should produce a saved image file so that the progression of the artwork can be observed.
