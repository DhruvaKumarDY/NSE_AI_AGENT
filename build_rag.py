from pathlib import Path

from rag import add_documents


DOCUMENT_FOLDER = Path(
    "data/nse_documents"
)


def load_documents():

    documents = []

    for file in DOCUMENT_FOLDER.glob("*"):

        if file.suffix.lower() == ".txt":

            text = file.read_text(
                encoding="utf-8"
            )

            if text.strip():

                documents.append(text)

    return documents


documents = load_documents()

print(
    f"Found {len(documents)} document(s)."
)


if documents:

    add_documents(documents)

    print(
        "Documents successfully added to ChromaDB."
    )

else:

    print(
        "No documents found."
    )