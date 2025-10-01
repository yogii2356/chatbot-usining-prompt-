import os
import requests
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

  
# State
  
class MovieState(TypedDict, total=False):
    user_input: str
    genre: Optional[str]
    movie_suggestion: Optional[str]


# TMDB Client

TMDB_API_KEY="32184b052374fbbdc600b3c79eab62ba"
# TMDB_API_KEY = os.getenv("32184b052374fbbdc600b3c79eab62ba")
# if not TMDB_API_KEY:
#     raise RuntimeError("Set TMDB_API_KEY environment variable")

TMDB_BASE = "https://api.themoviedb.org/3"

def tmdb_get(path, params=None):
    params = params or {}
    params["api_key"] = TMDB_API_KEY
    params["language"] = "en-US"
    r = requests.get(f"{TMDB_BASE}{path}", params=params, timeout=10)
    r.raise_for_status()
    return r.json()

def discover_movies_by_genre(genre_name: str, limit=3):
    # 1. Map genre name -> id
    genres = tmdb_get("/genre/movie/list")["genres"]
    genre_map = {g["name"].lower(): g["id"] for g in genres}
    gid = genre_map.get(genre_name.lower())
    if not gid:
        return []

    # 2. Discover movies
    data = tmdb_get("/discover/movie", {
        "with_genres": gid,
        "sort_by": "popularity.desc",
        "page": 1
    })
    results = data.get("results", [])[:limit]
    return [f"{m['title']} ({m.get('release_date','')[:4]}) {m['vote_average']}" for m in results]

  
# Nodes
  
def ask_user(state: MovieState) -> MovieState:
    print("What type of movie do you want?")
    state["user_input"] = input("You: ")
    return state

def router(state: MovieState) -> MovieState:
    ui = state.get("user_input", "").lower()
    if "comedy" in ui:
        state["genre"] = "comedy"
    elif "action" in ui:
        state["genre"] = "action"
    else:
        state["genre"] = None
    return state

def comedy_agent(state: MovieState) -> MovieState:
    movies = discover_movies_by_genre("comedy")
    state["movie_suggestion"] = f" Top Comedy Picks:\n" + "\n".join(movies)
    return state

def action_agent(state: MovieState) -> MovieState:
    movies = discover_movies_by_genre("action")
    state["movie_suggestion"] = f" Top Action Picks:\n" + "\n".join(movies)
    return state

  
# Build LangGraph
  
workflow = StateGraph(MovieState)

workflow.add_node("ask_user", ask_user)
workflow.add_node("router", router)
workflow.add_node("comedy_agent", comedy_agent)
workflow.add_node("action_agent", action_agent)

workflow.set_entry_point("ask_user")
workflow.add_edge("ask_user", "router")

workflow.add_conditional_edges(
    "router",
    lambda state: state["genre"],
    {
        "comedy": "comedy_agent",
        "action": "action_agent",
        None: "ask_user"  # fallback for invalid input
    }
)

workflow.add_edge("comedy_agent", END)
workflow.add_edge("action_agent", END)

app = workflow.compile()

  
# Run
  
if __name__ == "__main__":
    final_state = app.invoke({})
    print("\n Final Suggestion:\n", final_state.get("movie_suggestion"))
