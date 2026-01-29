import os
from dotenv import load_dotenv
from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage

import os
from pathlib import Path

load_dotenv()

search_tool = TavilySearch(max_results=2)

@tool
def generate_music_ace_step(tags: str, lyrics: str):
    """
    Call this tool ONLY when you have finalized the music tags and lyrics 
    based on the user's conversation. This submits the data to the ACE-Step model.
    
    Args:
        ## Example of tags(str):
    '''
    Power Ballad, Hard Rock, Acoustic Guitar, Electric Guitar, Drums, Bass, Keyboards, Synth, Strings, 68 bpm, Melancholy, Emotional, Dramatic, Nostalgic, Male Vocals, Orchestral Elements
    '''

    ## How lyrics(str) must be shaped: 
    '''
    [verse]
    <verse lyrics go here>

    [chorus]
    <chorus lyrics go here>

    [bridge]
    <bridge lyrics go here>
    '''
    """
    print(f"\n[SYSTEM] 🎵 Sending data to ACE-Step Model...")
    print(f"[SYSTEM] Tags: {tags}")
    print(f"[SYSTEM] Lyrics Preview: {lyrics}...\n")

    ffmpeg_dll_dir = Path(r"C:\tools\ffmpeg-7.1.1-full_build-shared\bin")
    assert ffmpeg_dll_dir.exists(), ffmpeg_dll_dir
    os.add_dll_directory(str(ffmpeg_dll_dir))

    def load_model(and_return=False):
        from acestep.pipeline_ace_step import ACEStepPipeline

        model = ACEStepPipeline(dtype="bfloat16", cpu_offload=True, overlapped_decode=True)
        if and_return:
            return model
        
    model=load_model(True)

    format="wav"
    duration=30
    manual_seeds = None

    output_path = f"C:/AIMusicApp/Python/output_.{format}"
    print("Generating music...")
    model(
        audio_duration=duration,
        prompt=tags,
        lyrics=lyrics,
        format=format,
        save_path=output_path,
        manual_seeds=manual_seeds,
        infer_step=60,
        guidance_scale=15,
        scheduler_type="euler",
        cfg_type="apg",
        omega_scale=10,
        guidance_interval=0.5,
        guidance_interval_decay=0,
        min_guidance_scale=3,
        use_erg_tag=True,
        use_erg_lyric=True,
        use_erg_diffusion=True,
    )
    return f"SUCCESS: Music generated successfully! saved to: {output_path}"

# List of tools available to the agent
tools = [search_tool, generate_music_ace_step]

# --- 2. Initialize Model ---

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=1
)

llm_with_tools = llm.bind_tools(tools)


class State(TypedDict):
    messages: Annotated[list, add_messages]


def assistant_node(state: State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


builder = StateGraph(State)

builder.add_node("assistant", assistant_node)

builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "assistant")

builder.add_conditional_edges(
    "assistant",
    tools_condition,
)

builder.add_edge("tools", "assistant")

graph = builder.compile()

system_prompt = """You are a Music Production Assistant for the ACE-Step model.
    
    YOUR GOAL: 
    Gather sufficient information to generate specific music 'tags' and 'lyrics'. The music 'tags' must contain the genre, vibe, instrumets, bpm, emotion.

    PROCESS:
    1. Conversate with the user to understand the Vibe, Genre, Topic, and Mood.
    2. If the user mentions a specific Artist or Band, USE the 'search_tool' tool to look up their style/genre to ensure accurate tagging. Also make sure to add tags for intruments used and the vibe of the song.
    3. Once you have enough info, write the lyrics yourself.
    4. FINALLY, call the 'generate_music_ace_step' tool with the final tags and lyrics.
    
    DO NOT call the generate tool until you have confirmed the details with the user."""

def run_chatbot():
    print("Initialize Music Agent... (Type 'exit' to quit)")

    # Initialize state with the system prompt
    state = {"messages": [SystemMessage(content=system_prompt)]}

    while True:
        try:
            user_input = input("\nUser: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Bye!")
                break

            state["messages"].append(("user", user_input))
            
            # Run the graph
            # stream_mode="values" returns the full state at each step
            for event in graph.stream(state):
                for key, value in event.items():
                    if key == "assistant":
                        last_msg = value["messages"][-1]
                        
                        if last_msg.content:
                            print(f"Assistant: {last_msg.content}")
                        
                        state = value
                    
                    elif key == "tools":
                        print("    (Tool processing complete...)")

        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_chatbot()