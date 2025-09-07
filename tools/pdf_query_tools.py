from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from PyPDF2 import PdfReader
import os


def load_faiss_index(pdf_path: str, faiss_dir: str):
    embeddings_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

    try:
        db = FAISS.load_local(faiss_dir, embeddings_model, allow_dangerous_deserialization=True)
    except Exception:
        reader = PdfReader(pdf_path)
        raw_text = ''
        for page in reader.pages:
            text = page.extract_text()
            if text:
                raw_text += text

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=400)
        texts = text_splitter.split_text(raw_text)

        db = FAISS.from_texts(texts, embeddings_model)
        os.makedirs(faiss_dir, exist_ok=True)
        db.save_local(faiss_dir)

    return db


def indian_constitution_pdf_query(query: str) -> str:
    db = load_faiss_index("tools/data/constitution.pdf", "db/faiss_index_constitution")
    retriever = db.as_retriever(k=4)
    docs = retriever.get_relevant_documents(query)
    answer = "\n\n".join([doc.page_content for doc in docs])
    return answer


def indian_laws_pdf_query(query: str) -> str:
    db = load_faiss_index("tools/data/BNS.pdf", "db/faiss_index_bns")
    retriever = db.as_retriever(k=4)
    docs = retriever.get_relevant_documents(query)
    answer = "\n\n".join([doc.page_content for doc in docs])
    return answer
