import streamlit as st


def about_page() -> None:
    st.title("About PrivateCode AI")
    st.markdown(
        """
        **PrivateCode AI** is an independent educational proof-of-concept for an on-premises
        AI coding copilot inspired by an enterprise private-codebook use case.

        It is not an official Planto.ai product and does not claim certified Z workstation
        or proprietary implementation compatibility.

        The application combines a local Ollama model, SQLite indexing, TF-IDF retrieval,
        and a Streamlit interface while avoiding external LLM APIs.
        """
    )
