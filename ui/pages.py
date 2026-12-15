import streamlit as st
from pathlib import Path

from config import DEFAULT_MODEL, OLLAMA_BASE_URL
from core.ollama_client import OllamaClient, OllamaError
from core.prompt_builder import build_system_prompt, build_rag_prompt
from core.code_generator import generate_code
from core.debugger import debug_code
from core.test_generator import generate_tests
from database.db_manager import DatabaseManager
from rag.indexer import index_project
from rag.retriever import retrieve_tfidf
from security.path_validator import validate_project_directory


def ollama_status(client: OllamaClient) -> dict:
    return client.status()


def status_pill(status: dict) -> None:
    if status["connected"]:
        st.success("Ollama connected (local)")
    else:
        st.warning("Ollama unavailable: start the local Ollama service.")


def dashboard_page(client: OllamaClient, db: DatabaseManager) -> None:
    st.title("Dashboard")
    st.caption("Your Code. Your Infrastructure. Your Intelligence.")
    status = ollama_status(client)
    projects = db.get_project(st.session_state.get("project_root", "")) if st.session_state.get("project_root") else None
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ollama", "Connected" if status["connected"] else "Offline")
    c2.metric("Local model", client.model)
    c3.metric("Indexed files", projects["file_count"] if projects else 0)
    c4.metric("Inference", "Local")
    st.subheader("Available features")
    st.write(
        "Coding chat • Private codebase RAG • Code generation • Debugging • "
        "Unit test generation • Privacy controls"
    )
    if st.button("Open AI Coding Assistant"):
        st.session_state.nav_page = "AI Coding Assistant"
        st.rerun()
    if not status["connected"]:
        st.error("Ollama is not reachable. Install Ollama, run 'ollama serve', and pull the default model.")


def chat_page(client: OllamaClient) -> None:
    st.title("AI Coding Assistant")
    task = st.selectbox(
        "Task",
        ["General Coding", "Code Generation", "Code Explanation", "Debugging", "Unit Test Generation", "Code Optimisation"],
    )
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    prompt = st.chat_input("Ask a programming question...")
    if prompt:
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Generating response locally..."):
                try:
                    answer = client.chat(prompt, build_system_prompt(task))
                    st.markdown(answer)
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})
                except OllamaError as exc:
                    st.error(str(exc))


def codebase_page(client: OllamaClient, db: DatabaseManager) -> None:
    st.title("Private Codebase Chat")
    folder = st.text_input("Project directory", value=st.session_state.get("project_folder", ""))
    col1, col2, col3 = st.columns(3)
    if col1.button("Index project"):
        root, error = validate_project_directory(folder)
        if error:
            st.error(error)
        else:
            st.session_state.project_folder = str(root)
            st.session_state.project_root = str(root)
            with st.spinner("Scanning and indexing local project..."):
                try:
                    result = index_project(root, db)
                    st.success(f"Indexed {result['file_count']} files and {result['chunk_count']} chunks.")
                except (OSError, PermissionError) as exc:
                    st.error(f"Indexing failed: {exc}")
    if col2.button("Re-index project"):
        root, error = validate_project_directory(folder)
        if error:
            st.error(error)
        else:
            with st.spinner("Re-indexing project..."):
                try:
                    result = index_project(root, db)
                    st.success(f"Re-indexed {result['file_count']} files and {result['chunk_count']} chunks.")
                    st.session_state.project_root = str(root)
                except (OSError, PermissionError) as exc:
                    st.error(f"Re-indexing failed: {exc}")
    if col3.button("Clear index"):
        root, error = validate_project_directory(folder)
        if error:
            st.error(error)
        else:
            db.clear_project(str(root))
            st.session_state.project_root = ""
            st.success("Local index cleared.")

    root = st.session_state.get("project_root")
    if root:
        info = db.get_project(root)
        if info:
            st.caption(f"Indexed files: {info['file_count']} • chunks: {info['chunk_count']} • last indexed: {info['last_indexed']}")

    query = st.text_area("Ask about this codebase")
    if st.button("Ask codebase"):
        root, error = validate_project_directory(folder)
        if error:
            st.error(error)
        elif not root:
            st.error("Select a valid project directory.")
        else:
            st.session_state.project_root = str(root)
            chunks = db.get_chunks(str(root))
            contexts = retrieve_tfidf(query, chunks, top_k=4)
            with st.expander("Retrieved context", expanded=True):
                if contexts:
                    for context in contexts:
                        st.markdown(
                            f"**{context['relative_path']}** — lines {context['start_line']}–{context['end_line']}"
                        )
                        st.code(context["text"])
                else:
                    st.warning("No relevant indexed context was retrieved.")
            with st.spinner("Generating local codebase answer..."):
                try:
                    answer = client.chat(build_rag_prompt(query, contexts), build_system_prompt("Code Explanation"))
                    st.markdown(answer)
                except OllamaError as exc:
                    st.error(str(exc))


def generator_page(client: OllamaClient) -> None:
    st.title("Code Generator")
    language = st.selectbox("Language", ["Python", "JavaScript", "TypeScript", "Java", "SQL", "HTML", "CSS", "Go", "Rust"])
    task = st.text_area("Task description")
    existing = st.text_area("Optional existing code")
    expected = st.text_input("Expected output")
    if st.button("Generate code"):
        if not task.strip():
            st.error("Enter a task description.")
        else:
            with st.spinner("Generating code locally..."):
                try:
                    answer = generate_code(language, task, existing, expected, client)
                    st.markdown(answer)
                    st.download_button(
                        "Download generated response",
                        answer,
                        file_name=f"generated_{language.lower()}_response.txt",
                        mime="text/plain",
                    )
                except OllamaError as exc:
                    st.error(str(exc))


def debugger_page(client: OllamaClient) -> None:
    st.title("Debugging Assistant")
    source = st.text_area("Source code", height=220)
    error = st.text_area("Error message or stack trace", height=180)
    if st.button("Diagnose"):
        if not source.strip() and not error.strip():
            st.error("Provide source code or an error message.")
        else:
            with st.spinner("Diagnosing locally..."):
                try:
                    st.markdown(debug_code(source, error, client))
                except OllamaError as exc:
                    st.error(str(exc))


def testing_page(client: OllamaClient) -> None:
    st.title("Unit Test Generator")
    language = st.selectbox("Language", ["Python", "JavaScript", "Java", "TypeScript"])
    source = st.text_area("Source code", height=260)
    if st.button("Generate tests"):
        if not source.strip():
            st.error("Provide source code.")
        else:
            with st.spinner("Generating tests locally..."):
                try:
                    answer = generate_tests(source, language, client)
                    st.markdown(answer)
                    suffix = "py" if language == "Python" else "txt"
                    st.download_button(
                        "Download test response",
                        answer,
                        file_name=f"generated_tests.{suffix}",
                        mime="text/plain",
                    )
                except OllamaError as exc:
                    st.error(str(exc))


def privacy_page(client: OllamaClient, db: DatabaseManager) -> None:
    st.title("Privacy & Security")
    status = ollama_status(client)
    c1, c2 = st.columns(2)
    c1.metric("LLM provider", "Ollama")
    c1.metric("Model", client.model)
    c1.metric("Inference mode", "Local")
    c2.metric("Connection", "Connected" if status["connected"] else "Offline")
    c2.metric("Endpoint", client.base_url)
    c2.metric("External LLM APIs", "None")
    st.info(
        "Source files and prompts used by the application are sent to the locally running "
        "Ollama service for inference, rather than to an external cloud LLM API."
    )
    st.write(
        "Scope: this configuration keeps inference traffic local to the configured localhost "
        "Ollama endpoint. It does not prove that the entire computer is disconnected from the internet."
    )
    st.subheader("Security controls")
    st.write(
        "- Secret and credential files are excluded.\n"
        "- `.git`, virtual environments, build folders, and binaries are excluded.\n"
        "- Indexing stays in the selected project.\n"
        "- Project path access is restricted to the selected directory.\n"
        "- Model requests are restricted to localhost.\n"
        "- No telemetry or external analytics are used.\n"
        "- Generated code is never executed automatically."
    )
