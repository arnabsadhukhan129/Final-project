from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from document_reader import *
import os
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCUMENT_DIR = os.path.join(BASE_DIR, "documents")
CHROMA_DIR = os.path.join(BASE_DIR, "chromaDB")

load_dotenv()
embeddings = OpenAIEmbeddings(
    api_key = os.getenv("OPENAI_API_KEY"),
    model = "text-embedding-3-small",
    request_timeout = 15,
    max_retries = 0
)

def create_vector_store(force_file=None):
    vector_store = Chroma(
        embedding_function = embeddings,
        collection_name = "my_collections",
        persist_directory = CHROMA_DIR
    )
    chunk = RecursiveCharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap = 50
    )
   
    for file in os.listdir(DOCUMENT_DIR):
        documents = []
        metadatas = []
        file_path = os.path.join(DOCUMENT_DIR,file)
        extension = os.path.splitext(file)[1].lower()

        if not os.path.isfile(file_path):
            continue

        # Generate File Hash
        with open(file_path,"rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()

        # Check Existing File
        existing_file = vector_store.get(
            where = {"source" : file}
        ) 

        # Skip Unchanged File
        if existing_file["ids"] and file != force_file:
            if all(
                metadata.get("file_hash") == file_hash
                for metadata in existing_file['metadatas']
            ):
                seen = set()
                duplicate_ids = []
                for doc_id, content in zip(
                    existing_file["ids"],
                    existing_file["documents"]
                ):
                    if content in seen:
                        duplicate_ids.append(doc_id)
                    else:
                        seen.add(content)
                if duplicate_ids:
                    vector_store.delete(ids=duplicate_ids)

                print(f"skipped: {file}")
                continue



        text:str = ""

        if extension == ".pdf":
            text = read_pdf(file_path)
        elif extension == '.pptx':
            text = read_ppt(file_path)
        elif extension == ".docx":
            text = read_word(file_path)
        elif extension in [".jpg", ".jpeg", ".png"]:
            text = read_image(file_path)
        elif extension == ".txt":
            text = read_txt(file_path)
        else:
            continue

        chunks = chunk.split_text(text)
        if not chunks:
            print(f"No text found: {file}")
            continue
        
        for item in chunks:
            documents.append(item)

            metadatas.append({
                "source": file,
                "file_type": extension,
                "file_hash": file_hash
            })
        
        # Insert New Document Chunks
        vector_store.add_texts(
            texts  = documents,
            metadatas = metadatas
        )

        # Delete Old Document Chunks
        if existing_file["ids"]:
            vector_store.delete(
                ids = existing_file["ids"]
            )
            print(f"Replaced: {file}")
        else:
            print(f"Inserted: {file}")
    print("Documents Stored Successfully in Vector DB")

if __name__ == "__main__":
    create_vector_store()
