from google.adk import Event, Workflow
import painter
import critic
import shared

def router(context, node_input):
    rounds = context.state.get("round", 0)
    feedback = context.state.get("critic_feedback", "")
    if "STOP" in str(feedback) or rounds >= shared.MAX_ITERATIONS:
        return Event(route="STOP")
    return Event(route="CONTINUE")

root_agent = Workflow(
    name="root_agent",
    edges=[("START", painter.painter_agent, critic.critic_agent, router),
           (router, {"CONTINUE": painter.painter_agent, "STOP" : shared.exit_loop}),],
)

