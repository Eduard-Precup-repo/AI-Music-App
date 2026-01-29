from langchain_core.tools import tool
from langchain_tavily import TavilySearch

@tool
def search_music_knowledge(query: str):
    """
    Use this tool ONLY after the user has specified a band or style. 
    It finds BPM, instruments, and vibes to ensure the AI generation is accurate.
    Use this to find:
    - Exact BPM for a genre or specific artist's song.
    - Common instruments used in a niche sub-genre.
    - Emotional vibe and sonic characteristics of a band.
    
    The query should be specific (e.g., 'Typical BPM and instruments for Synthwave music').
    """
    search = TavilySearch(max_results=2)
    return search.run(query)