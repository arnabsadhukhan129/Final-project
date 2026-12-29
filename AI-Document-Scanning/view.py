import asyncio
from graph_flow import graph
from vector import create_vector_store, DOCUMENT_DIR
from cache import get_cache,set_cache,clear_cache
from agents import initialize_agent
import streamlit as st
import os


@st.cache_resource
def initialize_documents():
    create_vector_store()
    return True


initialize_documents()

st.title("Document Scanner: ")
# File Upload
if "upload_key" not in st.session_state:
    st.session_state.upload_key = 0

with st.container(border=True):
    uploaded_files = st.file_uploader(
        "Choose Documents",
        type = ["pdf", "pptx", "docx", "txt", "png", "jpeg", "jpg"],
        accept_multiple_files = True,
        key=f"upload_{st.session_state.upload_key}"
    )

    upload_btn = st.button("Upload File")
    if upload_btn:
        if uploaded_files:
            with st.spinner("Uploading and indexing documents..."):
                os.makedirs(DOCUMENT_DIR, exist_ok=True)
                for file in uploaded_files:
                    file_path = os.path.join(
                        DOCUMENT_DIR,
                        os.path.basename(file.name)
                    )
                    with open(file_path, "wb") as f:
                        f.write(file.getbuffer())
                # Update Vector DB
                create_vector_store()

                # Clear old cached responses
                cache_result = clear_cache()

                st.session_state.upload_success = True
                st.session_state.upload_key += 1

                st.rerun()
                
        else:
            st.warning("Please select a file.")
    if st.session_state.pop("upload_success", False):
        st.toast(
            "Files uploaded and indexing completed.",
            icon="✅"
        )


textArea = st.text_area("Ask Something: ")
btn = st.button("Submit")

async def main(question):
    # Check Cache
    cached_response = get_cache(question)
    
    if cached_response is not None:
        # st.write("Cache Hit")
        st.write(f"Agent Reply: {cached_response}")
        return
    
    async with initialize_agent():
        response = await graph.ainvoke({
            "question": question
        })

    st.write(f"Agent Reply: {response['result']}")

    # Store Response in Redis
    set_cache(question,response['result'])

if btn:
    if textArea.strip():
        with st.spinner("Processing..."):
            asyncio.run(main(textArea))
    else:
        st.warning("Please enter a question.")