#from transformers import AutoModelForCausalLM, AutoTokenizer
from .documents_loader import DocumentLoader, Document
from .document_splitter import RecursiveTextSplitter, PythonSplitter
from typing import List
from .lexical_search import BM25
import numpy as np
import pprint


def main():

    path: str = "vllm-0.10.1"

    #Load files
    doc_loader = DocumentLoader(path)
    documents: List[Document] = doc_loader.load()

    #chunking txt and md files
    text_splitter = RecursiveTextSplitter()
    chunks = text_splitter.split_documents(documents["txt"]+documents["md"])

    #chunk python files
    py_splitter = PythonSplitter()
    py_chunks = py_splitter.split_documents(documents["py"])

    #add .py and .txt, .md in one list
    corpus: List[Document] = chunks+py_chunks

    #Retrieval
    # create bm25 object and index the corpus
    bm25 = BM25(corpus)
    bm25.inverted_index()
    
    # query the corpus
    query = "does the fish purr like a cat?"
    scores = bm25.get_scores(bm25.tokenizer(query), k=2, b=0.75) 
    print(max(scores))
    print(corpus[np.argmax(scores)])

if __name__ == "__main__":
    main()
