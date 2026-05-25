import os
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

def make_rag_retriever():
    docs = []
    for path in ["rag_data/runbooks.txt", "rag_data/incidents.txt"]:
        if os.path.exists(path):
            docs.extend(TextLoader(path, encoding="utf-8").load())
    if not docs:
        docs = [Document(page_content="No local docs found.")]
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)
    vs = Chroma.from_documents(
        documents=chunks,
        embedding=OpenAIEmbeddings(),
        collection_name="local_rag"
    )
    return vs.as_retriever(search_kwargs={"k": 3})