"""
LangGraph workflow definition for AI Wellness Coach.
"""
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from .nodes import (
    WellnessState,
    transcription_node,
    emotion_detection_node,
    habit_summarization_node,
    wellness_score_node,
    advice_generation_node,
)


import functools
from ..ollama.client import OllamaClient

def build_wellness_graph() -> StateGraph:
    """
    Build the wellness coach LangGraph workflow.
    The graph follows this flow:
    1. Conditional Entry: Transcribe audio or start from text.
    2. Emotion Detection
    3. Habit Summarization
    4. Wellness Score
    5. Advice Generation
    Returns:
        Compiled StateGraph
    """
    # Instantiate the Ollama client once
    ollama_client = OllamaClient()

    # Create partial functions for nodes that need the client
    emotion_node_partial = functools.partial(emotion_detection_node, ollama_client=ollama_client)
    habit_node_partial = functools.partial(habit_summarization_node, ollama_client=ollama_client)
    advice_node_partial = functools.partial(advice_generation_node, ollama_client=ollama_client)

    workflow = StateGraph(WellnessState)

    # Add nodes, using the partial functions for client-dependent nodes
    workflow.add_node("transcription", transcription_node)
    workflow.add_node("emotion_detection", emotion_node_partial)
    workflow.add_node("habit_summarization", habit_node_partial)
    workflow.add_node("wellness_score", wellness_score_node)
    workflow.add_node("advice_generation", advice_node_partial)

    # Conditional entry point
    def should_transcribe(state: WellnessState):
        if "transcript" in state and state["transcript"]:
            return "emotion_detection"
        if "audio_path" in state and state["audio_path"]:
            return "transcription"
        raise ValueError("No valid starting point. Need 'transcript' or 'audio_path'.")

    workflow.set_conditional_entry_point(should_transcribe)

    # Define edges for a linear workflow
    workflow.add_edge("transcription", "emotion_detection")
    workflow.add_edge("emotion_detection", "habit_summarization")
    workflow.add_edge("habit_summarization", "wellness_score")
    workflow.add_edge("wellness_score", "advice_generation")
    workflow.add_edge("advice_generation", END)

    return workflow.compile()


# Global graph instance
_graph_instance = None


def get_wellness_graph() -> StateGraph:
    """Get or create the global wellness graph instance."""
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = build_wellness_graph()
    return _graph_instance


async def run_wellness_workflow(audio_path: str, session_id: str = None, user_id: str = None) -> Dict[str, Any]:
    """
    Run the complete wellness coach workflow.

    Args:
        audio_path: Path to audio file
        session_id: Optional session identifier
        user_id: Optional user identifier

    Returns:
        Final state dictionary with all results
    """
    import uuid

    # Initialize state
    initial_state: WellnessState = {
        "audio_path": audio_path,
        "session_id": session_id or str(uuid.uuid4()),
        "user_id": user_id or "anonymous",
        "errors": [],
        "latencies": {},
    }

    # Get graph and run
    graph = get_wellness_graph()

    try:
        # Run the workflow
        final_state = await graph.ainvoke(initial_state)
        return dict(final_state)
    except Exception as e:
        initial_state["errors"].append(f"Workflow error: {str(e)}")
        return dict(initial_state)


from ..ollama.client import OllamaClient


def run_wellness_workflow_sync(
    audio_path: str = None,
    transcript: str = None,
    session_id: str = None,
    user_id: str = None
) -> Dict[str, Any]:
    """
    Synchronous version of wellness workflow.

    Args:
        audio_path: Path to audio file
        transcript: Optional pre-existing transcript
        session_id: Optional session identifier
        user_id: Optional user identifier

    Returns:
        Final state dictionary with all results
    """
    import uuid

    # Initialize state
    initial_state: WellnessState = {
        "session_id": session_id or str(uuid.uuid4()),
        "user_id": user_id or "anonymous",
        "errors": [],
        "latencies": {},
    }

    # Determine entry point based on input
    if transcript:
        initial_state["transcript"] = transcript
    elif audio_path:
        initial_state["audio_path"] = audio_path
    else:
        raise ValueError("Either audio_path or transcript must be provided.")

    # Get graph and run
    graph = get_wellness_graph()

    try:
        # Run the workflow synchronously. The conditional entry point will route it.
        final_state = graph.invoke(initial_state)
        return dict(final_state)
    except Exception as e:
        initial_state["errors"].append(f"Workflow error: {str(e)}")
        return dict(initial_state)

