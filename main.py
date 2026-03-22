import streamlit as st
import config
from agents.todo_agent import TodoAgent, list_todos, get_db_connection
from agents.research_agent import ResearchAgent
from agents.email_agent import EmailAgent
from agents.omni_agent import OmniAgent
from langchain_core.messages import HumanMessage, AIMessage
import pandas as pd
import base64

# --- Page Configuration ---
st.set_page_config(
    page_title="NOVA — Synthetic Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Premium Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Main Container Styling */
    .stApp {
        background-color: #050505;
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(124, 58, 237, 0.1) 0%, transparent 40%),
            radial-gradient(circle at 90% 80%, rgba(59, 130, 246, 0.1) 0%, transparent 40%);
        color: #f1f5f9;
    }

    /* Glassmorphism Effect for Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(9, 9, 11, 0.5) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Primary Buttons */
    .stButton>button {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.03) 100%);
        color: #f8fafc;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        font-weight: 500;
        letter-spacing: 0.5px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, rgba(255,255,255,0.05) 100%);
        border-color: rgba(168, 85, 247, 0.5);
        box-shadow: 0 8px 15px -3px rgba(168, 85, 247, 0.2);
        color: #fff;
    }

    /* Inputs and Text Areas */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: rgba(24, 24, 27, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        color: #f8fafc !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        transition: all 0.3s ease;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
    }

    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #a855f7 !important;
        box-shadow: 0 0 0 1px #a855f7, inset 0 2px 4px rgba(0,0,0,0.1) !important;
        background-color: rgba(24, 24, 27, 0.6) !important;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(9, 9, 11, 0.3);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px;
        color: #94a3b8;
        border: none;
        padding: 8px 16px;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: #f8fafc !important;
        border-bottom: none !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.2);
    }

    /* Alert Styling */
    .stAlert {
        background-color: rgba(24, 24, 27, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px);
    }

    /* Loading Animation */
    .loading-spinner {
        display: inline-block;
        width: 24px;
        height: 24px;
        border: 2px solid rgba(168, 85, 247, 0.2);
        border-radius: 50%;
        border-top-color: #a855f7;
        animation: spin 1s linear infinite;
    }

    @keyframes spin {
        to { transform: rotate(360deg); }
    }

    /* Hero Section */
    .hero {
        text-align: center;
        padding: 60px 0 40px;
        margin-bottom: 20px;
        position: relative;
    }

    .hero::before {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 150px;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(168, 85, 247, 0.5), transparent);
    }

    .hero h1 {
        font-family: 'Outfit', sans-serif;
        font-size: 4.5rem;
        font-weight: 800;
        background: linear-gradient(to bottom right, #ffffff 30%, #a1a1aa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.03em;
        margin-bottom: 8px;
        line-height: 1.1;
    }

    .hero p {
        font-size: 1.25rem;
        color: #94a3b8;
        font-weight: 400;
        letter-spacing: 0.02em;
    }

    /* Card Styling */
    .todo-card {
        background: rgba(24, 24, 27, 0.4);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        padding: 24px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        margin-bottom: 12px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.04);
    }

    .todo-card:hover {
        border-color: rgba(255, 255, 255, 0.15);
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.2), 0 4px 6px -2px rgba(0, 0, 0, 0.1);
    }

    /* Dataframes and Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.markdown("<h2 style='text-align: center; font-weight: 800; background: linear-gradient(135deg, #a855f7 0%, #3b82f6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -2px;'>NOVA CORE</h2>", unsafe_allow_html=True)

    # AI Icon using emoji with better styling
    st.markdown("""
    <div style='text-align: center; margin: 20px 0;'>
        <div style='font-size: 80px; line-height: 1;'>🧠</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🛠 Model Configuration")
    llm_mode = st.toggle("Enable Local Inference (Ollama)", value=False)
    
    current_mode = "ollama" if llm_mode else "groq"
    
    if llm_mode:
        st.success("🤖 Running on Contextual Local Engine")
        st.caption("Ollama is handling the cognition.")
    else:
        st.info("☁️ Running on Groq Cloud Cluster")
        st.caption("Llama-3.3-70B is handling the cognition.")
    
    st.markdown("---")
    st.markdown("### 📊 System Status")
    st.status("Neural Links Active")
    st.status("Database Synced")
    
    st.sidebar.markdown("---")
    st.sidebar.caption("NOVA v2.0 — Redefined Productivity")

# --- Configuration Check ---
if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_key_here":
    st.warning("⚠️ **Configuration Required**: GROQ_API_KEY is not set in your .env file. Please update it to use the app.")

# --- Hero Section ---
st.markdown("""
<div class="hero">
    <h1>NOVA</h1>
    <p>The Advanced Synthetic Productivity Suite</p>
</div>
""", unsafe_allow_html=True)

# --- Tabs ---
tab_omni, tab_research, tab_todo, tab_email = st.tabs(["⚡ Omni-Drive", "🔍 Intelligence", "📝 Tasks", "📧 Communications"])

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
        if st.button("EXECUTE SEARCH", use_container_width=True):
            if not research_query or not research_query.strip():
                st.warning("⚠️ Please enter a research query to proceed.")
            elif len(research_query.strip()) < 3:
                st.warning("⚠️ Query must be at least 3 characters long.")
            else:
                try:
                    with st.spinner("🔍 Decoding digital landscape... Searching for intelligence..."):
                        agent = ResearchAgent(mode=current_mode)
                        result_generator = agent.run(research_query.strip())

                        st.markdown("### 📊 Research Report")
                        st.markdown("---")
                        full_response = st.write_stream(result_generator)

                        if full_response and "⚠️ Synthesis Error" in full_response:
                            st.error(f"❌ Research failed.")
                        else:
                            st.success("✅ Research complete!")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")

    with col_clear:
        if st.button("🔄 CLEAR", use_container_width=True):
            st.rerun()

    # Additional info
    with st.expander("ℹ️ About Research Agent", expanded=False):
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
        if st.button("PROCESS INSTRUCTION", use_container_width=True):
            if not todo_input or not todo_input.strip():
                st.warning("⚠️ Please enter an instruction to proceed.")
            elif len(todo_input.strip()) < 3:
                st.warning("⚠️ Instruction must be at least 3 characters long.")
            else:
                try:
                    with st.spinner("⚙️ Allocating resources... Processing task..."):
                        agent = TodoAgent(mode=current_mode)
                        result = agent.run(todo_input.strip())

                        if result and not result.startswith("Agent Analysis Failure"):
                            st.success(f"✅ {result}")
                            st.info("💡 Tip: Use natural language like 'add task: finish report' or 'show my tasks'")
                        else:
                            st.error(f"❌ Processing failed: {result}")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")

    with col_clear2:
        if st.button("🔄 CLEAR", key="clear_todo", use_container_width=True):
            st.rerun()
    
    st.markdown("---")
    st.subheader("Active Task Queue")

    # Add refresh button
    col_refresh, col_stats = st.columns([0.2, 0.8])
    with col_refresh:
        if st.button("🔄 REFRESH", use_container_width=True):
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
            st.markdown(f"""
            <div style='text-align: right; color: #94a3b8;'>
                <strong>Total:</strong> {len(todos_df)} |
                <strong style='color: #a855f7;'>Pending:</strong> {pending_count} |
                <strong style='color: #28a745;'>Completed:</strong> {completed_count}
            </div>
            """, unsafe_allow_html=True)

        st.markdown("")

        for index, row in todos_df.iterrows():
            with st.container():
                # Enhanced card with better visual hierarchy
                status_emoji = "✅" if row['status'] == 'completed' else "⏳"
                status_color = "#28a745" if row['status'] == 'completed' else "#a855f7"
                card_opacity = "0.3" if row['status'] == 'completed' else "0.6"

                st.markdown(f"""
                <div class="todo-card" style="opacity: {card_opacity};">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div style="font-size: 1.1rem; color: #ffffff;">
                            <span style="font-size: 1.3rem; margin-right: 10px;">{status_emoji}</span>
                            {row['task']}
                        </div>
                        <div style="font-size: 0.8rem; color: #888; background: rgba(255, 255, 255, 0.05); padding: 5px 10px; border-radius: 5px;">
                            ID: {row['id']} | {row['status'].upper()}
                        </div>
                    </div>
                    <div style="font-size: 0.8rem; color: #888; margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255, 255, 255, 0.05);">
                        Created: {row['created_at']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns([0.15, 0.15, 0.7])
                with c1:
                    if row['status'] == 'pending':
                        if st.button("✅ COMPLETE", key=f"complete_{row['id']}", use_container_width=True):
                            try:
                                from agents.todo_agent import complete_todo
                                complete_todo(str(row['id']))
                                st.success(f"Task {row['id']} marked as complete!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                    else:
                        st.button("✅ COMPLETED", disabled=True, use_container_width=True)

                with c2:
                    if st.button("🗑️ DELETE", key=f"delete_{row['id']}", use_container_width=True):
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
        st.info("📝 Task queue is currently empty. Add your first task above!")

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
            st.warning("⚠️ Please enter a valid email address")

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
        if st.button("GENERATE DRAFT", use_container_width=True):
            if not all([to_email, subject, notes]):
                st.warning("⚠️ All fields are required: recipient, subject, and notes.")
            elif "@" not in to_email:
                st.warning("⚠️ Please enter a valid email address.")
            elif len(notes.strip()) < 10:
                st.warning("⚠️ Please provide more detailed notes (at least 10 characters).")
            else:
                try:
                    with st.spinner("🔄 Synthesizing communication... Creating professional draft..."):
                        agent = EmailAgent(mode=current_mode)
                        result = agent.draft_email(to_email.strip(), subject.strip(), notes.strip())

                        if result and not result.startswith("Error drafting email"):
                            st.session_state.drafted_body = result
                            st.success("✅ Draft generated successfully!")
                            # Switch to show the draft
                            st.rerun()
                        else:
                            st.error(f"❌ Draft generation failed: {result}")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")

    with col_clear3:
        if st.button("🗑️ CLEAR FORM", use_container_width=True):
            to_email = ""
            subject = ""
            notes = ""
            st.rerun()

    with col_reset:
        if st.button("🔄 RESET DRAFT", use_container_width=True):
            st.session_state.drafted_body = ""
            st.rerun()

    # Show draft if available
    if st.session_state.drafted_body:
        st.markdown("---")
        st.markdown("### ✉️ Refined Output")
        st.markdown("Review and edit the generated email below:")

        st.session_state.drafted_body = st.text_area(
            "📝 Final Polish",
            value=st.session_state.drafted_body,
            height=250,
            key="draft_editor"
        )

        # Email stats
        char_count = len(st.session_state.drafted_body)
        word_count = len(st.session_state.drafted_body.split())
        st.caption(f"📊 {word_count} words | {char_count} characters")

        # Send button with confirmation
        st.markdown("")
        col_send, _ = st.columns([0.3, 0.7])

        with col_send:
            if st.button("🚀 DISPATCH EMAIL", use_container_width=True):
                if not st.session_state.drafted_body.strip():
                    st.warning("⚠️ Email body cannot be empty.")
                else:
                    try:
                        with st.spinner("📡 Transmitting... Sending email..."):
                            agent = EmailAgent(mode=current_mode)
                            result = agent.send_email(
                                to_email.strip(),
                                subject.strip(),
                                st.session_state.drafted_body.strip()
                            )
                            if "successfully" in result:
                                st.success("✅ Transmission complete! Email sent successfully.")
                                st.session_state.drafted_body = ""
                                # Clear form
                                st.rerun()
                            else:
                                st.error(f"❌ Transmission failure: {result}")
                    except Exception as e:
                        st.error(f"❌ Send error: {str(e)}")

        # Email tips
        with st.expander("💡 Email Best Practices", expanded=False):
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
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #64748b; padding: 20px;'>
    <p>✨ NOVA v2.0 — Redefined Productivity | Synthesized with Intelligence</p>
    <p style='font-size: 0.8rem; margin-top: 8px;'>
        <a href='#' style='color: #a855f7; text-decoration: none; transition: opacity 0.2s;' onmouseover="this.style.opacity=0.8" onmouseout="this.style.opacity=1">Documentation</a> •
        <a href='#' style='color: #a855f7; text-decoration: none; transition: opacity 0.2s;' onmouseover="this.style.opacity=0.8" onmouseout="this.style.opacity=1">Support</a> •
        <a href='#' style='color: #a855f7; text-decoration: none; transition: opacity 0.2s;' onmouseover="this.style.opacity=0.8" onmouseout="this.style.opacity=1">GitHub</a>
    </p>
</div>
""", unsafe_allow_html=True)
