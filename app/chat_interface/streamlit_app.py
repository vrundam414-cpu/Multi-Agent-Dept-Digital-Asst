"""
Streamlit Chat Interface for the LLM Student Assistant.
"""

import streamlit as st
import json
from datetime import datetime
from orchestrator.agent_pipeline import get_pipeline
from utils.logger import logger

# Page configuration
st.set_page_config(
    page_title="LLM Student Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
st.sidebar.title("LLM Student Assistant")
st.sidebar.write("Multi-Agent Question Answering System")

# About
with st.sidebar.expander("About"):
    st.write("""
    This is a multi-agent LLM system that answers two types of questions:
    
    1. **Student Data**: CGPA, marks, comparisons, statistics
    2. **Knowledge**: Theoretical concepts from PDF documents
    
    The system uses intelligent routing to choose the best information source.
    """)

# Settings
st.sidebar.title("Settings")
show_pipeline = st.sidebar.checkbox("Show Pipeline Steps", value=False)
show_debug = st.sidebar.checkbox("Show Debug Info", value=False)

# Main interface
st.title("📚 LLM Student Assistant")
st.write("Ask questions about student data or course concepts!")

# Initialize pipeline
@st.cache_resource
def get_initialized_pipeline():
    """Initialize pipeline once and cache it."""
    return get_pipeline()

try:
    pipeline = get_initialized_pipeline()
except Exception as e:
    st.error(f"Failed to initialize pipeline: {e}")
    st.stop()

# Chat interface
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Display chat history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if show_debug and "metadata" in message:
            with st.expander("📊 Debug Info"):
                st.json(message["metadata"])

# Input
user_question = st.chat_input("Ask me anything...")

if user_question:
    # Add user message to history
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })
    
    # Display user message
    with st.chat_message("user"):
        st.write(user_question)
    
    # Process question
    with st.spinner("🤔 Thinking..."):
        try:
            pipeline_result = pipeline.process_question(user_question)
            response = pipeline_result.get("final_response", "No response generated")
            
            # Add assistant message to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "metadata": {
                    "execution_time": pipeline_result.get("execution_time", 0),
                    "steps_completed": len(pipeline_result.get("steps", [])),
                    "error": pipeline_result.get("error")
                }
            })
            
            # Display assistant response
            with st.chat_message("assistant"):
                st.write(response)
                
                # Show pipeline details if requested
                if show_pipeline:
                    with st.expander("📊 Pipeline Steps"):
                        for i, step in enumerate(pipeline_result.get("steps", []), 1):
                            st.write(f"**Step {i}: {step['step']}**")
                            if show_debug:
                                st.json(step.get("result", {}))
                
                # Show execution time
                st.caption(f"⏱️ Execution time: {pipeline_result.get('execution_time', 0):.2f}s")
        
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            error_message = f"Error: {e}"
            
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": error_message,
                "metadata": {"error": str(e)}
            })
            
            with st.chat_message("assistant"):
                st.error(error_message)

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

with col2:
    st.caption("Powered by Mistral 7B")

with col3:
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
