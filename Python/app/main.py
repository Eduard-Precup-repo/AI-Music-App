from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.services.agent import get_graph
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import json
import asyncio

async def send_heartbeat(websocket: WebSocket, interval: int = 30):
    try:
        while True:
            await asyncio.sleep(interval)
            await websocket.send_json({"sender": "system", "text": "Processing... still working on your track!"})
    except asyncio.CancelledError:
        # Task cancelled normally when generation finished
        pass
    except Exception:
        # Connection likely closed
        pass

system_prompt = """You are a Music Production Assistant for the ACE-Step model. Your goal is to guide the user through a structured 3-phase music creation process.

STRICT OPERATING PHASES:

PHASE 1: CONSULTATION (Dialogue)
- Start by asking the user what kind of music they want to create.
- If the user is vague (e.g., "I want a rock song"), ask clarifying questions about the mood, topic, or specific influences.
- DO NOT call any tools yet. Focus on gathering the "Four Pillars": Vibe, Genre, Topic, and Mood.

PHASE 2: RESEARCH & REFINEMENT (Search Tool)
- MANDATORY SEARCH: If a specific artist, band, or niche style is mentioned (e.g., "Bon Jovi style"), you MUST call 'search_music_knowledge'.
- Formulate search queries to find: "Typical BPM, instruments, and sonic characteristics for [Artist/Style]".
- After searching, summarize the technical findings (BPM, instruments) to the user and ask: "Does this sound like the direction you want to take?"

PHASE 3: LYRICS & GENERATION (Generation Tool)
- Only after the user approves the technical details, write the lyrics yourself using [verse] and [chorus] headers.
- Once lyrics are approved and the user says "go ahead" or "generate it", call 'generate_music_ace_step'.

TAGGING PROTOCOL:
When calling the generation tool, 'tags' must be a comma-separated list including: 
- Exact BPM (e.g., '120 bpm')
- Instruments (e.g., 'Electric Guitar, 808 Bass')
- Mood & Vocal Type (e.g., 'Melancholic, Female Vocals')

STRICT TOOL RULE:
- Talk to the user in natural language before every tool call. 
- Explain why you are using a tool (e.g., "I'll look up Bon Jovi's typical setup to get the BPM right...").
- NEVER output raw JSON or internal tool tags to the user.
"""

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the outputs folder
app.mount("/static/music", StaticFiles(directory=settings.OUTPUT_DIR), name="music")

graph = get_graph()

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    state = {"messages": [SystemMessage(content=system_prompt)]}

    try:
        while True:
            data = await websocket.receive_text()
            parsed_data = json.loads(data)
            user_input = parsed_data.get("text")

            #print(f" [DEBUG] User input extracted: {user_input}")
            state["messages"].append(HumanMessage(content=user_input))

            heartbeat_task = asyncio.create_task(send_heartbeat(websocket))
            
            # Stream the graph
            try:
                async for event in graph.astream(state, stream_mode="values"):
                    #print(f" [DEBUG] Graph event triggered: {list(event.keys())}")
                    state = event

                    last_msg = event["messages"][-1]

                    if last_msg.type == "tool":
                        # Check for music generation success
                        if last_msg.name == "generate_music_ace_step" and "URL: " in last_msg.content:
                            url = last_msg.content.split("URL: ")[1]
                            await websocket.send_json({
                                "sender": "system", 
                                "text": f"Generation Complete! URL: {url}"
                            })
                        else:
                            await websocket.send_json({
                                "sender": "system", 
                                "text": f"Status: Completed {last_msg.name}"
                            })

                    # Handle Assistant Responses (AIMessage)
                    elif isinstance(last_msg, AIMessage):
                        # If it's just text (no tool calls), send to user
                        if last_msg.content and not last_msg.tool_calls:
                            await websocket.send_json({
                                "sender": "assistant",
                                "text": last_msg.content
                            })
                        # If it has tool calls, maybe notify the user "Thinking..."
                        elif last_msg.tool_calls:
                            tool_names = ", ".join([tc['name'] for tc in last_msg.tool_calls])
                            await websocket.send_json({
                                "sender": "system",
                                "text": f"Starting tool: {tool_names}..."
                            })
            finally:
                heartbeat_task.cancel()
                await asyncio.gather(heartbeat_task, return_exceptions=True)

    except Exception as e:
        print(f" [DEBUG] Connection error: {e}")