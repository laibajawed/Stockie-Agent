import streamlit as st
from agents import Runner, set_tracing_export_api_key, trace, SQLiteSession
from my_agents import Financial_Analyst
from decouple import config
from openai.types.responses import ResponseTextDeltaEvent
import asyncio

# Load API key and setup tracing
openai_key = config("OPEN_API_KEY")
set_tracing_export_api_key(openai_key)

# Each user/session in Streamlit gets their own agent session
if "agent_session" not in st.session_state:
    st.session_state.agent_session = SQLiteSession("conversation_123")

# Centered title & subtitle
st.markdown("<h1 style='text-align: center;'>📈 Stockie</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: gray;'>💼 Your Personal Financial Analyst Agent</h3>", unsafe_allow_html=True)


# Display chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input box
if prompt := st.chat_input("Ask me about stocks..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Agent response (streaming)
    with st.chat_message("assistant"):
        message_placeholder = st.empty()

        async def run_agent_stream():
            partial_output = ""  # ✅ fresh buffer for this run
            with trace("Financial Analysis Workflow", group_id="financial-analysis-group"):
                result = Runner.run_streamed(
                    starting_agent=Financial_Analyst,
                    input=prompt,
                    session=st.session_state.agent_session,
                )

                async for event in result.stream_events():
                    if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
                        partial_output += event.data.delta
                        # Show streaming with cursor
                        message_placeholder.markdown(partial_output + "▌")

            return partial_output

        # Run the async coroutine
        final_output = asyncio.run(run_agent_stream())

        # ✅ Re-render final output so Markdown links work
        message_placeholder.markdown(final_output)

        st.session_state.messages.append({"role": "assistant", "content": final_output})

