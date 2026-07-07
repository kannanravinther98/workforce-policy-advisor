"""RAG pipeline for Workforce Policy Advisor."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
INDEX_DIR = PROJECT_ROOT / ".faiss_index"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

SYSTEM_PROMPT = """You are a Workforce Policy Advisor for a global consulting firm's People & Culture team.

Rules:
- Answer ONLY using the provided policy context.
- If the answer is not in the context, say: "I don't have that information in the available policies."
- Cite the source document filename(s) in your answer.
- Be concise and practical. Use bullet points for multi-part answers.
- Do not provide legal advice; recommend contacting HR or People & Culture for edge cases.

Context:
{context}
"""


def _get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0,
            api_key=api_key,
        )

    from langchain_community.chat_models import ChatOllama

    return ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "llama3.2"),
        temperature=0,
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
    )


def _load_documents(data_dir: Path = DATA_DIR):
    loader = DirectoryLoader(
        str(data_dir),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=True,
        use_multithreading=True,
    )
    return loader.load()


def _get_embeddings():
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
            api_key=api_key,
        )

    from langchain_community.embeddings import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def _build_vectorstore(data_dir: Path = DATA_DIR, index_dir: Path = INDEX_DIR) -> FAISS:
    embeddings = _get_embeddings()

    if index_dir.exists():
        return FAISS.load_local(
            str(index_dir),
            embeddings,
            allow_dangerous_deserialization=True,
        )

    docs = _load_documents(data_dir)
    if not docs:
        raise FileNotFoundError(f"No markdown files found in {data_dir}")

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    ).split_documents(docs)

    vectorstore = FAISS.from_documents(chunks, embeddings)
    index_dir.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(index_dir))
    return vectorstore


@lru_cache(maxsize=1)
def build_chain(data_dir: str | None = None):
    """Build and cache the retrieval chain. Rebuild index if data_dir changes."""
    path = Path(data_dir) if data_dir else DATA_DIR
    vectorstore = _build_vectorstore(path)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{input}"),
        ]
    )

    llm = _get_llm()
    document_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, document_chain)


def rebuild_index(data_dir: Path = DATA_DIR, index_dir: Path = INDEX_DIR) -> None:
    """Delete cached index and rebuild from source documents."""
    import shutil

    build_chain.cache_clear()
    if index_dir.exists():
        shutil.rmtree(index_dir)
    _build_vectorstore(data_dir, index_dir)


def ask(question: str, data_dir: str | None = None) -> dict:
    """Run a single question through the RAG chain."""
    chain = build_chain(data_dir)
    return chain.invoke({"input": question})
