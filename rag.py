import os
import chromadb
import cohere

from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "nse_knowledge"
EMBED_MODEL = "embed-v4.0"

API_KEY = os.getenv("COHERE_API_KEY")

if not API_KEY:
    raise ValueError("COHERE_API_KEY is missing from .env")

co = cohere.ClientV2(
    api_key=API_KEY
)

chroma_client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME
)


def create_embeddings(texts, input_type):

    response = co.embed(
        model=EMBED_MODEL,
        texts=texts,
        input_type=input_type,
        embedding_types=["float"],
    )

    return response.embeddings.float


def add_documents(documents):

    if not documents:
        return

    embeddings = create_embeddings(
        documents,
        "search_document"
    )

    ids = [
        f"nse_doc_{i}"
        for i in range(len(documents))
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
    )


def search_documents(query, n_results=3):

    query_embedding = create_embeddings(
        [query],
        "search_query"
    )[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
    )

    documents = results.get(
        "documents",
        [[]]
    )[0]

    return documents