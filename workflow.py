from google.adk import Agent, Workflow
import painter
import critic

root_agent = Workflow(
    name="root_agent",
    edges=[("START", painter.painter_agent, critic.critic_agent)],
)

