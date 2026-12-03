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


class Engine():

    def __init__(self) -> None:
        ...

    def load_rag_dataset(self, path: str) -> RagDataset:

        with open(path) as f:
            questions: Dict[str, List[Dict[str, str]]] = json.load(f)

        return RagDataset(rag_questions=questions['rag_questions'])

    def student_search_results(self, bm25, dataset: RagDataset, top_k=10) -> StudentSearchResults:

        responses: List[MinimalSearchResults] = []
        for query in dataset.rag_questions:
            response: MinimalSearchResults = self.get_minimal_search_results(bm25, query, top_k)
            responses.append(response)
        return StudentSearchResults(search_results=responses,
                                    k=top_k)
    def get_minimal_search_results(self, bm25, query, top_k) -> MinimalSearchResults:

        results ,scores = bm25.get_scores(bm25.tokenizer(query.question))
        return MinimalSearchResults(question_id=query.question_id,
                                    question=query.question,
                                    retrieved_sources=results)         

    def upload_results(self, results: StudentSearchResults, path: str) -> None:
        
        output_path = Path(path)
        json_data = results.model_dump_json(indent=4)
        output_path.write_text(json_data)


def main():

    path: str = "data/raw/vllm-0.10.1"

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

    #create bm25 object and index the corpus
    bm25 = BM25(corpus)
    bm25.inverted_index()

    # Creat engine and start the generation process of the answers
    engine = Engine()
    rag_dataset: RagDataset = engine.load_rag_dataset("data/datasets/public/UnansweredQuestions/dataset_docs_public.json")
    student_search_results = engine.student_search_results(bm25, rag_dataset, 5)
    engine.upload_results(student_search_results, "data/output/search_results.json")


if __name__ == "__main__":
    main()
