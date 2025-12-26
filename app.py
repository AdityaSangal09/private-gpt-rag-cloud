import streamlit as st
import tempfile
import os
from rag_engine import load_llm, create_vector_db, get_qa_chain

st.set_page_config(page_title="PrivateGPT (Ollama Edition)", layout="wide")
st.title("Private Local-GPT")

if "processed" not in st.session_state:
    st.session_state.processed = False

if "llm" not in st.session_state:
    with st.spinner("🔌 Connecting to Ollama (Llama-3)..."):
        try:
            st.session_state.llm = load_llm()
            st.success("Connected to Ollama!")
        except Exception as e:
            st.error(f" Connection Failed: {e}")
            st.info("Make sure you downloaded Ollama from ollama.com and ran 'ollama run llama3' in your terminal!")
            st.stop()

with st.sidebar:
    st.header("Document Upload")
    uploaded_file = st.file_uploader("Choose a PDF", type="pdf")
    
    if uploaded_file and not st.session_state.processed:
        if st.button("Process Document"):
            with st.spinner("Processing..."):
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uploaded_file.read())
                        tmp_path = tmp.name
                    
                    st.session_state.db = create_vector_db(tmp_path)
                    st.session_state.chain = get_qa_chain(st.session_state.db, st.session_state.llm)
                    st.session_state.processed = True
                    os.remove(tmp_path) 
                    st.success("Ready! Ask me anything related to doc(s).")
                except Exception as e:
                    st.error(f"Error processing PDF: {e}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your PDF..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if st.session_state.processed:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.chain.invoke(prompt)
                    answer = response["result"]
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Error generating answer: {e}")
    else:
        st.warning("Please upload and process a document first.")