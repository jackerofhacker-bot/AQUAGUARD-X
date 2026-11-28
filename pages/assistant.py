"""
AQUAGUARD X - AQUA AI Conversational Assistant Page
Context-aware interactive hydraulic intelligence grounded on live SQLite telemetry,
active anomalies, and facility operating protocols.
"""

import streamlit as st
from ai.assistant import aqua_ai
import config

EXAMPLE_PROMPTS = [
    "Is there any leakage in Block A?",
    "How much water was wasted today?",
    "Which building consumes the most water?",
    "Explain the current pipeline status.",
    "What should I do if pressure suddenly drops?",
    "How can our university save more water?",
    "Generate a water conservation report."
]

def render():
    st.markdown("""
    <div style="margin-bottom: 14px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">AQUA AI &bull; Intelligent Water Assistant</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Context-Aware Natural Language Interface Grounded on Real-Time Hydraulic Telemetry</p>
    </div>
    """, unsafe_allow_html=True)

    # Initialize chat history in session state
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = [
            {
                "role": "assistant",
                "content": (
                    f"👋 **Hello! I am AQUA AI**, your autonomous water management assistant for {config.ORGANIZATION}.\n\n"
                    "I am actively monitoring all 7 campus zones, analyzing pressure-flow correlations, and ready to assist you. "
                    "Select one of the quick prompts below or type your question!"
                )
            }
        ]

    # Quick Prompt Pills
    st.markdown("##### ⚡ Quick Hackathon Demonstration Questions:")
    col_pills1, col_pills2, col_pills3, col_pills4 = st.columns(4)
    
    with col_pills1:
        if st.button("🏢 Leak in Block A?", key="p1", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[0])
    with col_pills2:
        if st.button("💸 Water Wasted Today?", key="p2", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[1])
    with col_pills3:
        if st.button("📊 Highest Consumer?", key="p3", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[2])
    with col_pills4:
        if st.button("🌐 Pipeline Status?", key="p4", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[3])

    col_pills5, col_pills6, col_pills7, col_pills8 = st.columns(4)
    with col_pills5:
        if st.button("⚠️ Pressure Drop SOP?", key="p5", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[4])
    with col_pills6:
        if st.button("🌱 Save More Water?", key="p6", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[5])
    with col_pills7:
        if st.button("📄 Generate Report?", key="p7", use_container_width=True):
            _submit_query(EXAMPLE_PROMPTS[6])
    with col_pills8:
        if st.button("🧹 Clear Chat History", key="p8", use_container_width=True):
            st.session_state["chat_history"] = []
            st.rerun()

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Render Chat History
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state["chat_history"]:
            with st.chat_message(msg["role"], avatar="💧" if msg["role"] == "assistant" else "👤"):
                st.markdown(msg["content"])

    # User Input Field
    user_query = st.chat_input("Ask AQUA AI about leakage, zones, telemetry, or conservation...")
    if user_query:
        _submit_query(user_query)

def _submit_query(query: str):
    """Processes query, obtains grounded response, and refreshes UI."""
    st.session_state["chat_history"].append({"role": "user", "content": query})
    
    # Grounded response from AQUA AI
    response = aqua_ai.respond(query)
    st.session_state["chat_history"].append({"role": "assistant", "content": response})
    st.rerun()

