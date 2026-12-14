
import streamlit as st
import time
from io import BytesIO
from pypdf import PdfReader
from streamlit_node_editor import st_node_editor
from gradio_client import Client

st.set_page_config(
    page_title="ORION | Personal AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.stApp{background:#080d19;color:#eef2ff;font-family:Inter,sans-serif}
[data-testid="stSidebar"]{background:#0d1424;border-right:1px solid #25334c}
[data-testid="stSidebar"] *{color:#e8edf8}
.block-container{max-width:1100px;padding-top:2rem;padding-bottom:2rem}
.orion-brand{text-align:center;padding:12px 0 28px}
.orion-brand .symbol{font-size:42px;color:#a5afff}
.orion-brand h1{font-size:30px;letter-spacing:5px;margin:0;color:#fff}
.orion-brand p{font-size:10px;letter-spacing:4px;color:#8292b0;margin:4px 0 0}
.hero{text-align:center;padding:36px 10px 28px}
.hero-icon{width:72px;height:72px;border-radius:23px;background:linear-gradient(135deg,#344d9c,#7549b8);display:flex;align-items:center;justify-content:center;margin:0 auto 20px;font-size:36px;box-shadow:0 0 40px #686bff55}
.hero h1{font-size:clamp(26px,5vw,42px);font-weight:800;letter-spacing:-1px;color:#fff}
.hero h1 span{color:#929fff}
.hero p{color:#91a0ba;font-size:14px}
[data-testid="stChatMessage"]{background:#111b2e;border:1px solid #25344e;border-radius:15px;padding:14px;color:#fff}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] *{color:#fff!important}
[data-testid="stChatInput"]{background:#fff!important;border:2px solid #657bff!important;border-radius:14px!important}
[data-testid="stChatInput"] textarea{color:#000!important;background:#fff!important;-webkit-text-fill-color:#000!important;caret-color:#000!important}
[data-testid="stChatInput"] textarea::placeholder{color:#777!important;-webkit-text-fill-color:#777!important;opacity:1!important}
.stTextInput input,.stTextArea textarea{color:#000!important;background:#fff!important;-webkit-text-fill-color:#000!important}
.stButton button{background:linear-gradient(100deg,#5275ff,#8957e8);color:#fff!important;border:0;border-radius:10px;font-weight:600}
.stButton button:hover{border:1px solid #a5afff;color:#fff!important}
div[data-testid="stFileUploader"]{background:#111b2e;border:1px solid #25344e;border-radius:12px;padding:12px}
.status{color:#55d6a5;font-size:12px}
.footer{text-align:center;color:#74839e;font-size:11px;padding:25px 0}
@media(max-width:600px){.block-container{padding:1rem}.hero{padding:22px 5px}.hero h1{font-size:27px}}
</style>
""", unsafe_allow_html=True)



@st.cache_resource(show_spinner=False)
def get_universal_ai_client():
    return Client("Zacheus10/free-ai-chat", verbose=False)


def ask_universal_ai(prompt, history=None):
    clean_history = []

    for item in (history or [])[-8:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content", "")

        if role in ("user", "assistant") and isinstance(content, str):
            if content.strip():
                clean_history.append({
                    "role": role,
                    "content": content[:1200]
                })

    model_prompt = (
        "You are ORION, a helpful universal AI assistant. "
        "Answer questions about any subject, including education, "
        "science, technology, programming, mathematics, history, "
        "general knowledge and everyday topics. "
        "Use simple English and Hinglish when appropriate. "
        "Explain difficult topics step by step with examples. "
        "Do not invent facts or claim to have verified current information. "
        "For educational questions, provide clear structured answers. "
        "Keep answers relevant to the user's question.\n\n"
        f"User question:\n{prompt}"
    )

    client = get_universal_ai_client()

    result = client.predict(
    model_prompt,
    640,
    0.7,
    api_name="/generate"
)
    if isinstance(result, (list, tuple)):
        extracted = ""

        for part in result:
            if isinstance(part, str) and part.strip():
                extracted = part
                break

            if isinstance(part, list):
                for message in reversed(part):
                    if isinstance(message, dict):
                        if message.get("role") == "assistant":
                            content = message.get("content")
                            if isinstance(content, str) and content.strip():
                                extracted = content
                                break

            if extracted:
                break

        result = extracted

    answer = str(result).strip()

    if not answer:
        raise RuntimeError("The AI model returned an empty response.")

    return answer


def get_local_answer(prompt):
    q = prompt.lower().strip()

    if any(term in q for term in ["normalization", "normalisation", "noramlazation", "noramlization", "normalazation", "normalizaton", "normalizatoin"]):
        return """
## Database Normalization

Normalization organizes database tables to reduce duplicate data and improve consistency.

### 1NF - First Normal Form
- Every cell contains a single value.
- No repeating groups are allowed.

### 2NF - Second Normal Form
- The table must be in 1NF.
- Every non-key attribute must depend on the whole candidate key.

### 3NF - Third Normal Form
- The table must be in 2NF.
- There must be no transitive dependency of non-key attributes on a candidate key.

### BCNF - Boyce-Codd Normal Form
- For every non-trivial functional dependency, the determinant must be a superkey.

### Advantages
1. Reduces data redundancy.
2. Improves data consistency.
3. Helps prevent insertion, update and deletion anomalies.
"""

    if "serializability" in q or "serializable" in q:
        return """
## Serializability

Serializability checks whether a concurrent schedule produces the same result as some serial execution of the transactions.

### Conflict Serializability
A schedule is conflict-serializable when its precedence graph is acyclic.

Steps:
1. Create one node for each transaction.
2. Add an edge for each conflicting operation on the same data item.
3. If the graph has no cycle, the schedule is conflict-serializable.
"""

    if "primary key" in q:
        return """
## Primary Key

A primary key is a field, or combination of fields, that uniquely identifies each row in a table.

Properties:
- Values must be unique.
- NULL values are not allowed.
- A table has one primary-key constraint, which may contain multiple columns.

Example: Student_ID in a Student table.
"""

    if "foreign key" in q:
        return """
## Foreign Key

A foreign key is a field, or group of fields, that references a candidate key in another or the same table. It helps maintain referential integrity between related tables.
"""

    if "dbms" in q or "database management" in q:
        return """
## DBMS

A Database Management System (DBMS) is software used to define, store, retrieve and manage data.

Examples: MySQL, PostgreSQL, Oracle and SQLite.

Main advantages:
1. Controls data redundancy.
2. Supports data security and access control.
3. Helps maintain data consistency.
4. Supports backup and recovery.
5. Allows controlled data sharing.
"""

    if "python" in q:
        return """
## Python

Python is a high-level, general-purpose programming language known for readable syntax.

Common uses:
1. Automation
2. Web development
3. Data analysis
4. Artificial intelligence and machine learning
5. Scripting and education

Example:

```python
print("Hello, ORION!")
```
"""

    if "operating system" in q or q == "os" or "process" in q:
        return """
## Operating System

An operating system manages computer hardware and provides services to applications.

Main responsibilities include process management, memory management, file management, device management and security.

Examples include Windows, Linux and macOS.
"""

    if any(word in q for word in ["hello", "hi", "hey"]):
        return "Hello! I am ORION. What would you like to learn or work on today?"

    if "who are you" in q:
        return "I am ORION, your personal assistant. This project is currently running in Python demo mode."

    return "I am ORION. This demo can currently explain DBMS, normalization, serializability, primary keys, foreign keys, Python and operating systems. A live generative AI model is not connected yet."


def get_answer(prompt, history=None):
    try:
        with st.spinner("ORION is thinking..."):
            return ask_universal_ai(prompt, history or [])

    except Exception as error:
        fallback = get_local_answer(prompt)

        if "This demo can currently explain" in fallback:
            return (
                "The free shared AI model is temporarily unavailable "
                "or its daily quota is exhausted. Please try later."
            )

        return (
            fallback
            + "\n\n*The universal AI model is temporarily unavailable; "
            "showing a local fallback answer.*"
        )



def orion_add_workflow(step, status="Completed", detail=""):
    if "workflow_logs" not in st.session_state:
        st.session_state.workflow_logs = []

    st.session_state.workflow_logs.append({
        "time": time.strftime("%H:%M:%S"),
        "step": step,
        "status": status,
        "detail": str(detail)[:300]
    })

    st.session_state.workflow_logs = st.session_state.workflow_logs[-100:]


def orion_intent_category(prompt):
    q = prompt.lower()

    categories = {
        "Education": ["study", "exam", "learn", "explain", "education"],
        "Programming": ["python", "code", "program", "debug", "function"],
        "Science": ["science", "physics", "chemistry", "biology", "universe"],
        "Mathematics": ["math", "calculate", "equation", "formula", "solve"],
        "Research": ["research", "analysis", "history", "topic", "compare"],
        "General Knowledge": ["who", "when", "where", "why", "what"]
    }

    for category, keywords in categories.items():
        if any(word in q for word in keywords):
            return category

    return "General Question"



if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am ORION, your personal AI assistant. How can I help you today?"
        }
    ]

if "tasks" not in st.session_state:
    st.session_state.tasks = []


with st.sidebar:
    st.markdown("""
    <div class="orion-brand">
      <div class="symbol">✦</div>
      <h1>ORION</h1>
      <p>PERSONAL AI</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Workspace")

    section = st.radio(
        "Navigation",
        [
            "AI Chat",
            "Workflow",
            "Study Assistant",
            "Coding Assistant",
            "PDF Reader",
            "Research",
            "Tasks",
            "Settings"
            "Workflow Builder",
],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**Personal Workspace**")
    st.caption("Your intelligent assistant")

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! I am ORION. How can I help you today?"
            }
        ]
        st.rerun()


st.markdown(
    f"### {section}　　　　　　　　　 <span class='status'>● ORION is ready</span>",
    unsafe_allow_html=True
)


if section == "AI Chat":

    st.markdown("""
    <div class="hero">
      <div class="hero-icon">✦</div>
      <h1>Your ideas. <span>My intelligence.</span></h1>
      <p>Your personal assistant for learning, creating and getting things done.</p>
    </div>
    """, unsafe_allow_html=True)

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask ORION anything...")

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        category = orion_intent_category(prompt)

        orion_add_workflow(
            "User input received",
            "Completed",
            prompt
        )

        orion_add_workflow(
            "Intent analysis completed",
            "Completed",
            category
        )

        orion_add_workflow(
            "Universal AI request submitted",
            "Started",
            "Sending request to the connected AI model."
        )

        try:
            with st.status("ORION is processing your request...", expanded=True) as tracker:
                tracker.write("Step 1: User request received.")
                tracker.write(f"Step 2: Intent category: {category}")
                tracker.write("Step 3: Connecting to Universal AI model.")

                answer = get_answer(
                    prompt,
                    st.session_state.messages[:-1]
                )

                if any(word in answer.lower() for word in [
                    "temporarily unavailable",
                    "quota is exhausted",
                    "showing a local fallback"
                ]):
                    orion_add_workflow(
                        "AI service unavailable; fallback response shown",
                        "Fallback",
                        answer[:250]
                    )
                    tracker.update(
                        label="AI unavailable — fallback response shown",
                        state="error"
                    )
                else:
                    orion_add_workflow(
                        "AI response generated",
                        "Completed",
                        "Response returned to ORION Chat."
                    )
                    tracker.write("Step 4: Response received successfully.")
                    tracker.update(
                        label="ORION workflow completed",
                        state="complete"
                    )

        except Exception as error:
            answer = "ORION could not complete this request. Please try again."
            orion_add_workflow(
                "AI execution failed",
                "Failed",
                str(error)
            )

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        st.rerun()



elif section == "Workflow":

    st.title("ORION Agent Workflow")
    st.caption("Execution timeline of actual ORION operations.")

    logs = st.session_state.get("workflow_logs", [])

    total = len(logs)
    completed = sum(1 for item in logs if item["status"] == "Completed")
    failed = sum(1 for item in logs if item["status"] in ("Failed", "Fallback"))

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Events", total)
    col2.metric("Completed", completed)
    col3.metric("Issues", failed)

    st.divider()
    st.subheader("Execution Timeline")

    if logs:
        for item in reversed(logs):
            status = item["status"]

            symbol = {
                "Completed": "✅",
                "Started": "🔄",
                "Failed": "❌",
                "Fallback": "⚠️"
            }.get(status, "•")

            with st.container(border=True):
                st.markdown(
                    f"**{symbol} {item['step']}**"
                )
                st.caption(
                    f"Time: {item['time']} · Status: {status}"
                )

                if item["detail"]:
                    st.write(item["detail"])

    else:
        st.info(
            "No workflow activity yet. Open AI Chat and ask ORION a question."
        )

    if st.button("Clear Workflow History"):
        st.session_state.workflow_logs = []
        st.rerun()



elif section == "Workflow Builder":

    st.title("ORION Visual Workflow Builder")
    st.caption("Create and connect AI agent nodes visually, like n8n.")

    NODE_DEFS = {
        "User Input": {
            "category": "Input",
            "headerColor": "#38bdf8",
            "inputs": [],
            "outputs": [{"name": "Question", "type": "STRING"}],
            "params": [{
                "key": "question",
                "label": "Question",
                "type": "textarea",
                "default": "Explain Artificial Intelligence"
            }]
        },
        "Intent Router": {
            "category": "Routing",
            "headerColor": "#a78bfa",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Route", "type": "STRING"}],
            "params": [{
                "key": "mode",
                "label": "Routing",
                "type": "select",
                "default": "Automatic",
                "options": ["Automatic"]
            }]
        },
        "General AI Agent": {
            "category": "Agents",
            "headerColor": "#818cf8",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Answer", "type": "STRING"}],
            "params": [{
                "key": "role", "label": "Agent role",
                "type": "string", "default": "General questions"
            }]
        },
        "Study Agent": {
            "category": "Agents",
            "headerColor": "#34d399",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Answer", "type": "STRING"}],
            "params": [{
                "key": "role", "label": "Agent role",
                "type": "string", "default": "Educational questions"
            }]
        },
        "Coding Agent": {
            "category": "Agents",
            "headerColor": "#fbbf24",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Answer", "type": "STRING"}],
            "params": [{
                "key": "role", "label": "Agent role",
                "type": "string", "default": "Programming questions"
            }]
        },
        "Research Agent": {
            "category": "Agents",
            "headerColor": "#38bdf8",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Answer", "type": "STRING"}],
            "params": [{
                "key": "role", "label": "Agent role",
                "type": "string", "default": "Research requests"
            }]
        },
        "Task Agent": {
            "category": "Agents",
            "headerColor": "#fb923c",
            "inputs": [{"name": "Question", "type": "STRING"}],
            "outputs": [{"name": "Answer", "type": "STRING"}],
            "params": [{
                "key": "role", "label": "Agent role",
                "type": "string", "default": "Task management"
            }]
        },
        "Response Output": {
            "category": "Output",
            "headerColor": "#34d399",
            "inputs": [
                {"name": "General", "type": "STRING"},
                {"name": "Study", "type": "STRING"},
                {"name": "Coding", "type": "STRING"},
                {"name": "Research", "type": "STRING"},
                {"name": "Task", "type": "STRING"}
            ],
            "outputs": [],
            "params": [{
                "key": "format",
                "label": "Response format",
                "type": "select",
                "default": "Markdown",
                "options": ["Markdown", "Plain text"]
            }]
        }
    }

    initial_nodes = [
        {"id": "input", "type": "User Input", "x": 40, "y": 220,
         "params": {"question": "Explain Artificial Intelligence"}},
        {"id": "router", "type": "Intent Router", "x": 330, "y": 220,
         "params": {"mode": "Automatic"}},
        {"id": "general", "type": "General AI Agent", "x": 650, "y": 20,
         "params": {"role": "General questions"}},
        {"id": "study", "type": "Study Agent", "x": 650, "y": 150,
         "params": {"role": "Educational questions"}},
        {"id": "coding", "type": "Coding Agent", "x": 650, "y": 280,
         "params": {"role": "Programming questions"}},
        {"id": "research", "type": "Research Agent", "x": 650, "y": 410,
         "params": {"role": "Research requests"}},
        {"id": "task", "type": "Task Agent", "x": 650, "y": 540,
         "params": {"role": "Task management"}},
        {"id": "output", "type": "Response Output", "x": 1050, "y": 250,
         "params": {"format": "Markdown"}}
    ]

    initial_connections = [
        {"id": "e1", "fromNode": "input", "fromPort": 0, "toNode": "router", "toPort": 0},
        {"id": "e2", "fromNode": "router", "fromPort": 0, "toNode": "general", "toPort": 0},
        {"id": "e3", "fromNode": "router", "fromPort": 0, "toNode": "study", "toPort": 0},
        {"id": "e4", "fromNode": "router", "fromPort": 0, "toNode": "coding", "toPort": 0},
        {"id": "e5", "fromNode": "router", "fromPort": 0, "toNode": "research", "toPort": 0},
        {"id": "e6", "fromNode": "router", "fromPort": 0, "toNode": "task", "toPort": 0},
        {"id": "e7", "fromNode": "general", "fromPort": 0, "toNode": "output", "toPort": 0},
        {"id": "e8", "fromNode": "study", "fromPort": 0, "toNode": "output", "toPort": 1},
        {"id": "e9", "fromNode": "coding", "fromPort": 0, "toNode": "output", "toPort": 2},
        {"id": "e10", "fromNode": "research", "fromPort": 0, "toNode": "output", "toPort": 3},
        {"id": "e11", "fromNode": "task", "fromPort": 0, "toNode": "output", "toPort": 4}
    ]

    st.write("Drag nodes, connect output ports to input ports, and edit node parameters.")

    graph = st_node_editor(
        NODE_DEFS,
        initial_nodes=initial_nodes,
        initial_connections=initial_connections,
        height=720,
        key="orion_visual_workflow"
    )

    if graph:
        st.session_state["orion_visual_graph"] = graph

    graph_state = st.session_state.get(
        "orion_visual_graph",
        {"nodes": initial_nodes, "connections": initial_connections}
    )

    import json

    st.caption(
        f"Nodes: {len(graph_state.get('nodes', []))} · "
        f"Connections: {len(graph_state.get('connections', []))}"
    )

    st.download_button(
        "Download Workflow JSON",
        json.dumps(graph_state, indent=2),
        file_name="orion_workflow.json",
        mime="application/json"
    )

    if st.button("Run Workflow", type="primary"):
        nodes = graph_state.get("nodes", [])
        edges = graph_state.get("connections", [])

        input_node = next(
            (n for n in nodes if n["type"] == "User Input"), None
        )

        if not input_node:
            st.error("Add a User Input node.")
        else:
            question = input_node.get("params", {}).get("question", "").strip()

            if not question:
                st.warning("Enter a question inside the User Input node.")
            else:
                q = question.lower()

                if any(x in q for x in ["python", "code", "program", "debug"]):
                    agent_type, agent_id, port = "Coding Agent", "coding", 2
                elif any(x in q for x in ["study", "exam", "learn", "subject"]):
                    agent_type, agent_id, port = "Study Agent", "study", 1
                elif any(x in q for x in ["research", "literature"]):
                    agent_type, agent_id, port = "Research Agent", "research", 3
                elif any(x in q for x in ["task", "todo", "remind"]):
                    agent_type, agent_id, port = "Task Agent", "task", 4
                else:
                    agent_type, agent_id, port = "General AI Agent", "general", 0

                pairs = {
                    (e["fromNode"], e["toNode"]) for e in edges
                }

                required = {
                    ("input", "router"),
                    ("router", agent_id),
                    (agent_id, "output")
                }

                if not required.issubset(pairs):
                    st.error("The selected agent path is not fully connected. Reconnect the nodes.")
                else:
                    try:
                        with st.status("Executing ORION workflow...", expanded=True) as status:
                            st.write("1. User Input received")
                            st.write("2. Intent Router selected:", agent_type)
                            st.write("3. Sending request to AI model")

                            runner = globals().get("ask_universal_ai")
                            if callable(runner):
                                answer = runner(question, [])
                            else:
                                fallback = globals().get("get_answer")
                                if not callable(fallback):
                                    raise RuntimeError("No AI answer function is configured.")
                                try:
                                    answer = fallback(question, [])
                                except TypeError:
                                    answer = fallback(question)

                            st.write("4. Response Output received")
                            status.update(label="Workflow finished", state="complete")

                        st.subheader("Workflow Result")
                        st.markdown(answer)

                    except Exception as error:
                        status.update(label="Workflow failed", state="error")
                        st.error(str(error))

    with st.expander("View workflow data"):
        st.json(graph_state)


elif section == "Study Assistant":

    st.title("Study Assistant")
    st.write("Ask a study question or revise a topic.")

    study_question = st.text_input(
        "Enter your question",
        key="study_question"
    )

    if st.button("Get Explanation", key="study_button"):
        if study_question.strip():
            st.markdown(get_answer(study_question))
        else:
            st.warning("Please enter a question.")


elif section == "Coding Assistant":

    st.title("Coding Assistant")
    st.write("Ask about Python and basic programming concepts.")

    coding_question = st.text_input(
        "What do you want to understand?",
        key="coding_question"
    )

    if st.button("Ask ORION", key="coding_button"):
        if coding_question.strip():
            st.markdown(get_answer(coding_question))
        else:
            st.warning("Please enter a question.")


elif section == "PDF Reader":

    st.title("ORION PDF Reader")
    st.write("Upload a text-based PDF to extract and search its contents.")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file is not None:
        try:
            reader = PdfReader(BytesIO(uploaded_file.getvalue()))

            pages = [
                (i + 1, page.extract_text() or "")
                for i, page in enumerate(reader.pages)
            ]

            full_text = "\n\n".join(
                f"Page {number}\n{text}"
                for number, text in pages
            )

            st.success(
                f"PDF loaded: {uploaded_file.name} · {len(pages)} pages"
            )

            if full_text.strip():
                st.text_area(
                    "Extracted text",
                    full_text,
                    height=320
                )

                st.download_button(
                    "Download extracted text",
                    full_text,
                    file_name="orion_extracted_text.txt",
                    mime="text/plain"
                )

                search_term = st.text_input(
                    "Search inside this PDF",
                    key="pdf_search"
                )

                if search_term.strip():
                    matches = [
                        (number, text)
                        for number, text in pages
                        if search_term.lower() in text.lower()
                    ]

                    if matches:
                        st.success(
                            f"Found matches on {len(matches)} page(s)."
                        )

                        for number, text in matches:
                            with st.expander(f"Page {number}"):
                                st.write(text)
                    else:
                        st.warning("No matching text was found.")

            else:
                st.warning(
                    "No selectable text was found. This may be a scanned PDF and needs OCR."
                )

        except Exception as error:
            st.error(f"Could not read this PDF: {error}")


elif section == "Research":

    st.title("Research Planner")

    topic = st.text_input(
        "Enter a research topic",
        key="research_topic"
    )

    if st.button("Create Research Outline", key="research_button"):
        if topic.strip():
            st.markdown(
                f"""## Research outline: {topic}

1. Introduction and background
2. Problem statement
3. Research objectives
4. Related work and literature
5. Proposed methodology
6. Expected results
7. Limitations
8. References to verify"""
            )

            st.info(
                "This creates a starter outline; it does not perform live web research."
            )
        else:
            st.warning("Please enter a topic.")


elif section == "Tasks":

    st.title("Task Manager")

    new_task = st.text_input(
        "Enter a task",
        key="new_task"
    )

    if st.button("Add Task", key="add_task"):
        if new_task.strip():
            st.session_state.tasks.append(
                {"text": new_task.strip(), "done": False}
            )
            st.rerun()
        else:
            st.warning("Please enter a task.")

    st.divider()

    if not st.session_state.tasks:
        st.info("You have no tasks yet.")

    for index, task in enumerate(st.session_state.tasks):
        left, right = st.columns([5, 1])

        with left:
            checked = st.checkbox(
                task["text"],
                value=task["done"],
                key=f"task_{index}"
            )
            st.session_state.tasks[index]["done"] = checked

        with right:
            if st.button("Delete", key=f"delete_{index}"):
                st.session_state.tasks.pop(index)
                st.rerun()

    completed = sum(
        1 for task in st.session_state.tasks if task["done"]
    )

    st.caption(
        f"Completed: {completed} / {len(st.session_state.tasks)}"
    )


elif section == "Settings":

    st.title("Settings")
    st.write("Project: ORION Personal AI")
    st.write("Language: Python")
    st.write("Interface: Streamlit")
    st.write("Current mode: Python demo")

    st.info(
        "Chat replies are predefined demo responses. Live AI, voice and persistent cloud memory are not connected yet."
    )


st.markdown(
    '<div class="footer">ORION PERSONAL AI · BUILT WITH PYTHON</div>',
    unsafe_allow_html=True
)
