import asyncio
from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from root_agent import root_agent, init_canvas

async def main():
    init_canvas()
    svc = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name="painting", session_service=svc)
    await svc.create_session(app_name="painting", user_id="u", session_id="s")
    msg = types.Content(role="user", parts=[types.Part(text="Start painting.")])
    with open("conversation_log.txt", "w", encoding="utf-8") as log:
        async for event in runner.run_async(user_id="u", session_id="s", new_message=msg):
            for part in (event.content.parts if event.content else []):
                if part.function_call:
                    line = f"[{event.author}] TOOL {part.function_call.name}({part.function_call.args})"
                    print(line[:120])
                elif part.text:
                    line = f"[{event.author}] {part.text}"
                    print(line)
                else:
                    continue
                log.write(line + "\n\n")

asyncio.run(main())
