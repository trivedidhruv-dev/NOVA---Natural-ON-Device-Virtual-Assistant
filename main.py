import streamlit as st
import config
from agents.todo_agent import TodoAgent, list_todos, get_db_connection
from agents.research_agent import ResearchAgent
from agents.email_agent import EmailAgent
from agents.omni_agent import OmniAgent
from langchain_core.messages import HumanMessage, AIMessage
import pandas as pd
import base64
import html
from pathlib import Path
import laetus_demo

# --- Page Configuration ---
st.set_page_config(
    page_title="NOVA — Operations Agent",
    page_icon=":material/hub:",
    layout="wide",
    initial_sidebar_state="auto"
)

# --- Design system (assets/style.css) ---
with open(Path(__file__).parent / "assets" / "style.css", encoding="utf-8") as _css:
    st.markdown(f"<style>{_css.read()}</style>", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.markdown("<div class='nv-mark'>NOVA</div><div class='nv-mark-sub'>Multi-agent operations core</div>",
                unsafe_allow_html=True)

    st.markdown("<div class='nv-side-label'>View</div>", unsafe_allow_html=True)
    presentation = st.toggle("Presentation mode", value=True,
                             help="Shows only the Laetus Living demo. Turn off to see every NOVA agent.")

    st.markdown("<div class='nv-side-label'>Model</div>", unsafe_allow_html=True)
    llm_mode = st.toggle("Run locally with Ollama", value=False)

    current_mode = "ollama" if llm_mode else "groq"

    if llm_mode:
        st.caption("Ollama on this machine is handling the reasoning.")
    else:
        st.caption(f"Groq cloud · {config.DEFAULT_MODEL} is handling the reasoning.")

    st.markdown("<div class='nv-side-label'>System</div>"
                "<div class='nv-health'><i></i>Agents connected</div>"
                "<div class='nv-health'><i></i>Task database synced</div>"
                "<div class='nv-health'><i></i>Approval required before sending</div>",
                unsafe_allow_html=True)

    st.sidebar.caption("NOVA v2.1")

# --- Configuration Check ---
if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_key_here":
    st.warning("GROQ_API_KEY is not set in your .env file. The Laetus demo still runs; the other agents need the key.",
               icon=":material/key:")

# --- Header (hidden in presentation mode) ---
if not presentation:
    st.markdown("""
    <div class="nv-head">
        <h1>NOVA</h1>
        <p>The Advanced Synthetic Productivity Suite</p>
    </div>
    """, unsafe_allow_html=True)

# --- Presentation mode: Laetus demo only ---
if presentation:
    laetus_demo.render(current_mode)
    st.markdown("<div class='nv-foot'>Built on NOVA · LangGraph multi-agent core · "
                "human approval on every outbound action</div>", unsafe_allow_html=True)
    st.stop()

# --- Tabs ---
tab_laetus, tab_omni, tab_research, tab_todo, tab_email = st.tabs([
    ":material/apartment: Laetus demo", ":material/bolt: Omni-Drive", ":material/travel_explore: Intelligence",
    ":material/checklist: Tasks", ":material/mail: Communications"])

# --- Laetus Living demo tab ---
with tab_laetus:
    laetus_demo.render(current_mode)

# --- Omni-Drive Tab ---
with tab_omni:
    st.subheader("Omni-Drive Supervisor")
    st.caption("Interact natively with NOVA. The agent will autonomously route tasks to Research, Todo, or Email.")

    if "omni_messages" not in st.session_state:
        st.session_state.omni_messages = []

    # Display conversation history
    for msg in st.session_state.omni_messages:
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        with st.chat_message(role):
            st.markdown(msg.content)

    prompt = st.chat_input("Ask NOVA to research AI, add a task, or draft an email...")
    if prompt:
        # User input execution
        st.session_state.omni_messages.append(HumanMessage(content=prompt))
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                omni_agent = OmniAgent(mode=current_mode)
                response_stream = omni_agent.stream_response(st.session_state.omni_messages)
                full_response = st.write_stream(response_stream)
                st.session_state.omni_messages.append(AIMessage(content=full_response))
            except Exception as e:
                st.error(f"Omni-Drive Execution Error: {str(e)}")

# --- Research Tab ---
with tab_research:
    st.subheader("Deep Research Agent")

    # Input validation
    research_query = st.text_input(
        "Initiate neural search query...",
        placeholder="e.g., 'Latest breakthroughs in quantum computing summarization'",
        key="research_query"
    )

    col_run, col_clear = st.columns([0.2, 0.8])

    with col_run:
        if st.button("Execute search", type="primary", width="stretch"):
            if not research_query or not research_query.strip():
                st.warning("Please enter a research query to proceed.")
            elif len(research_query.strip()) < 3:
                st.warning("Query must be at least 3 characters long.")
            else:
                try:
                    with st.spinner("Decoding digital landscape... Searching for intelligence..."):
                        agent = ResearchAgent(mode=current_mode)
                        result_generator = agent.run(research_query.strip())

                        st.markdown("### Research report")
                        st.markdown("---")
                        full_response = st.write_stream(result_generator)

                        if full_response and "⚠️ Synthesis Error" in full_response:
                            st.error(f"Research failed.")
                        else:
                            st.success("Research complete!")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

    with col_clear:
        if st.button("Clear", icon=":material/refresh:", width="stretch"):
            st.rerun()

    # Additional info
    with st.expander("About the research agent", expanded=False):
        st.markdown("""
        The NOVA Research Agent can:
        - Search the web for current information
        - Synthesize findings into comprehensive reports
        - Provide actionable insights

        **Tips for better results:**
        - Use specific keywords
        - Be clear about what you're looking for
        - Try different phrasings if needed
        """)

# --- Todo Tab ---
with tab_todo:
    st.subheader("Natural Language Task Processor")

    todo_input = st.text_input(
        "Give NOVA an instruction...",
        placeholder="e.g., 'I need to finish the design report by 5 PM tomorrow'",
        key="todo_input"
    )

    col_process, col_clear2 = st.columns([0.2, 0.8])

    with col_process:
        if st.button("Process instruction", type="primary", width="stretch"):
            if not todo_input or not todo_input.strip():
                st.warning("Please enter an instruction to proceed.")
            elif len(todo_input.strip()) < 3:
                st.warning("Instruction must be at least 3 characters long.")
            else:
                try:
                    with st.spinner("Allocating resources... Processing task..."):
                        agent = TodoAgent(mode=current_mode)
                        result = agent.run(todo_input.strip())

                        if result and not result.startswith("Agent Analysis Failure"):
                            st.success(f"{result}")
                            st.info("Tip: Use natural language like 'add task: finish report' or 'show my tasks'")
                        else:
                            st.error(f"Processing failed: {result}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

    with col_clear2:
        if st.button("Clear", icon=":material/refresh:", key="clear_todo", width="stretch"):
            st.rerun()
    
    st.markdown("---")
    st.subheader("Active Task Queue")

    # Add refresh button
    col_refresh, col_stats = st.columns([0.2, 0.8])
    with col_refresh:
        if st.button("Refresh", icon=":material/refresh:", width="stretch"):
            st.rerun()

    try:
        from agents.todo_agent import get_all_todos_df
        todos_df = get_all_todos_df()
    except Exception as e:
        st.error(f"Database error: {str(e)}")
        todos_df = pd.DataFrame()

    if not todos_df.empty:
        # Show stats
        pending_count = len(todos_df[todos_df['status'] == 'pending'])
        completed_count = len(todos_df[todos_df['status'] == 'completed'])

        with col_stats:
            st.markdown(f"<div class='nv-count'><b>{len(todos_df)}</b> total · <b>{pending_count}</b> pending · "
                        f"<b>{completed_count}</b> done</div>", unsafe_allow_html=True)

        st.markdown("")

        for index, row in todos_df.iterrows():
            with st.container():
                done_cls = "done" if row['status'] == 'completed' else ""
                st.markdown(f"""
                <div class="nv-task {done_cls}">
                    <b>{html.escape(str(row['task']))}</b>
                    <small>#{row['id']} · {row['status']} · {row['created_at']}</small>
                </div>
                """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns([0.15, 0.15, 0.7])
                with c1:
                    if row['status'] == 'pending':
                        if st.button("Complete", icon=":material/check:", key=f"complete_{row['id']}", width="stretch"):
                            try:
                                from agents.todo_agent import complete_todo
                                complete_todo(str(row['id']))
                                st.success(f"Task {row['id']} marked as complete!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                    else:
                        st.button("Completed", icon=":material/done_all:", disabled=True, width="stretch")

                with c2:
                    if st.button("Delete", icon=":material/delete:", key=f"delete_{row['id']}", width="stretch"):
                        try:
                            from agents.todo_agent import delete_todo
                            delete_todo(str(row['id']))
                            st.success(f"Task {row['id']} deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")

                with c3:
                    st.markdown("")  # Empty column for spacing

                st.markdown("<br/>", unsafe_allow_html=True)
    else:
        st.info("Task queue is currently empty. Add your first task above!")

# --- Email Tab ---
with tab_email:
    st.subheader("Strategic Communication Agent")

    # Initialize session state
    if "drafted_body" not in st.session_state:
        st.session_state.drafted_body = ""

    # Email form
    col_to, col_sub = st.columns(2)
    with col_to:
        to_email = st.text_input(
            "Target Recipient",
            placeholder="name@corporation.com",
            key="to_email"
        )
        # Validate email format
        if to_email and "@" not in to_email:
            st.warning("Please enter a valid email address")

    with col_sub:
        subject = st.text_input(
            "Protocol Subject",
            placeholder="e.g., Q3 Financial Review",
            key="subject"
        )

    notes = st.text_area(
        "Neural Notes",
        placeholder="Input rough bullet points or context for the agent to refine...",
        height=120,
        key="notes"
    )

    col_btn1, col_clear3, col_reset = st.columns([0.2, 0.4, 0.4])

    with col_btn1:
        if st.button("Generate draft", type="primary", width="stretch"):
            if not all([to_email, subject, notes]):
                st.warning("All fields are required: recipient, subject, and notes.")
            elif "@" not in to_email:
                st.warning("Please enter a valid email address.")
            elif len(notes.strip()) < 10:
                st.warning("Please provide more detailed notes (at least 10 characters).")
            else:
                try:
                    with st.spinner("Synthesizing communication... Creating professional draft..."):
                        agent = EmailAgent(mode=current_mode)
                        result = agent.draft_email(to_email.strip(), subject.strip(), notes.strip())

                        if result and not result.startswith("Error drafting email"):
                            st.session_state.drafted_body = result
                            st.success("Draft generated successfully!")
                            # Switch to show the draft
                            st.rerun()
                        else:
                            st.error(f"Draft generation failed: {result}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

    with col_clear3:
        if st.button("Clear form", icon=":material/backspace:", width="stretch"):
            to_email = ""
            subject = ""
            notes = ""
            st.rerun()

    with col_reset:
        if st.button("Reset draft", icon=":material/restart_alt:", width="stretch"):
            st.session_state.drafted_body = ""
            st.rerun()

    # Show draft if available
    if st.session_state.drafted_body:
        st.markdown("---")
        st.markdown("### Refined output")
        st.markdown("Review and edit the generated email below:")

        st.session_state.drafted_body = st.text_area(
            "Final polish",
            value=st.session_state.drafted_body,
            height=250,
            key="draft_editor"
        )

        # Email stats
        char_count = len(st.session_state.drafted_body)
        word_count = len(st.session_state.drafted_body.split())
        st.caption(f"{word_count} words | {char_count} characters")

        # Send button with confirmation
        st.markdown("")
        col_send, _ = st.columns([0.3, 0.7])

        with col_send:
            if st.button("Dispatch email", icon=":material/send:", type="primary", width="stretch"):
                if not st.session_state.drafted_body.strip():
                    st.warning("Email body cannot be empty.")
                else:
                    try:
                        with st.spinner("Transmitting... Sending email..."):
                            agent = EmailAgent(mode=current_mode)
                            result = agent.send_email(
                                to_email.strip(),
                                subject.strip(),
                                st.session_state.drafted_body.strip()
                            )
                            if "successfully" in result:
                                st.success("Transmission complete! Email sent successfully.")
                                st.session_state.drafted_body = ""
                                # Clear form
                                st.rerun()
                            else:
                                st.error(f"Transmission failure: {result}")
                    except Exception as e:
                        st.error(f"Send error: {str(e)}")

        # Email tips
        with st.expander("Email best practices", expanded=False):
            st.markdown("""
            **Professional Email Guidelines:**
            - Keep subject lines clear and specific
            - Use a professional tone
            - Be concise and direct
            - Include a clear call-to-action if needed
            - Proofread before sending

            **Common mistakes to avoid:**
            - Vague subject lines
            - Too much jargon
            - Forgetting to proofread
            - Missing context
            """)

# --- Footer ---
st.markdown("<div class='nv-foot'>NOVA v2.1 · LangGraph multi-agent core · human approval on every outbound action</div>",
            unsafe_allow_html=True)
