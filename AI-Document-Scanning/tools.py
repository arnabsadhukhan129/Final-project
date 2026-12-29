from mcp.server.fastmcp import FastMCP
from langchain_chroma import Chroma
from vector import embeddings, CHROMA_DIR

mcp = FastMCP("Document Tools")

vectore_store = Chroma(
    embedding_function = embeddings,
    collection_name = "my_collections",
    persist_directory = CHROMA_DIR
)

@mcp.tool()
def document_search(questions:list[str]) -> str:
    '''Search separately for each subject or entity in the user question.'''
    text:str = ""
    vectors = embeddings.embed_documents(questions)
    for question, vector in zip(questions, vectors):
        similarity_search_result = vectore_store.similarity_search_by_vector(
            embedding = vector,
            k = 5
        )
        text += f"\nSearch Query: {question}\n"

        for result in similarity_search_result:
            text += f"Source: {result.metadata['source']}\n"
            text += result.page_content + "\n\n"
    return text

if __name__ == "__main__":
    mcp.run()

