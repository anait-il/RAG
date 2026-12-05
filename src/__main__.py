#from transformers import AutoModelForCausalLM, AutoTokenizer
from .documents_loader import DocumentLoader, Document
from .document_splitter import RecursiveTextSplitter, PythonSplitter
from typing import List
from .lexical_search import BM25
import numpy as np
import json
from  pathlib import Path
import pprint
from .data_models import RagDataset, StudentSearchResults, MinimalSource, MinimalSearchResults
from rank_bm25 import BM25Okapi
from .engine import Engine


def main():

    corpus_path: str = "data/raw/vllm-0.10.1"

    #Load files
    doc_loader = DocumentLoader(corpus_path)
    documents: List[Document] = doc_loader.load()

    #chunking txt and md files
    text_splitter = RecursiveTextSplitter()
    chunks = text_splitter.split_documents(documents["txt"]+documents["md"])

    #chunk python files
    py_splitter = PythonSplitter()
    py_chunks = py_splitter.split_documents(documents["py"])

    #add .py and .txt, .md in one list
    corpus: List[MinimalSource] = chunks

    #create bm25 object and index the corpus
    bm25 = BM25(corpus)
    bm25.inverted_index()

    # Creat engine and start the generation process of the answers
    engine = Engine([doc.page_content for doc in corpus], corpus)
    rag_dataset: RagDataset = engine.load_rag_dataset("data/datasets/public/UnansweredQuestions/dataset_docs_public.json")
    student_search_results = engine.student_search_results(bm25, rag_dataset, 10)
    engine.upload_results(student_search_results, "data/output/search_results.json")


if __name__ == "__main__":
    main()
