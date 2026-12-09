import os
from google.adk.models.lite_llm import Agent, LiteLlm

model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)

critic_agent = Agent(
    name="critic_agent",
    instruction=""
)