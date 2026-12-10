from typing import List, Dict
from .lexical_search import BM25
import json
from  pathlib import Path
from .data_models import RagDataset, StudentSearchResults, MinimalSource, MinimalSearchResults
from tqdm import tqdm


class Engine():

    def __init__(self, corpus, bm25: BM25) -> None:
        self.corpus = corpus
        self.bm25 = bm25
        self.documents = [doc.page_content for doc in self.corpus]

    def load_rag_questions(self, path: str) -> RagDataset:

        with open(path) as f:
            questions: Dict[str, List[Dict[str, str]]] = json.load(f)

        if not questions:
            print(f"Error: The datasets is empty, please provide Questions to be loaded!")
            exit(1)
        question = questions['rag_questions'][0]
        return RagDataset(rag_questions=[question])

    def student_search_results(self, dataset: RagDataset, top_k: int) -> StudentSearchResults:

        responses: List[MinimalSearchResults] = []
        #self.tokenized_corpus = [bm25.tokenizer(doc) for doc in self.corpus]
        for query in tqdm(dataset.rag_questions, desc="Process scores..."):
            response: MinimalSearchResults = self.get_minimal_search_results(self.bm25.tokenizer(query.question), query, top_k)            
            responses.append(response)
        return StudentSearchResults(search_results=responses, k=top_k)

    def get_minimal_search_results(self, tokenized_query, query, top_k: int) -> MinimalSearchResults:

        results ,scores = self.bm25.get_scores(self.bm25.tokenizer(query.question), top_k, 2, 0.10)
        #bm25 = BM25Okapi(self.tokenized_corpus)
        #scores = bm25.get_scores(tokenized_query)
        #results = np.argpartition(scores, -top_k)[-top_k:]
        #results = [self.minimalsource[i] for i in sorted(results, reverse=True)]
        return MinimalSearchResults(question_id=query.question_id,
                                    question=query.question,
                                    retrieved_sources=results)         

    def upload_results(self, results: StudentSearchResults, path: str) -> None:
        
        output_path = Path(path)
        json_data = results.model_dump_json(indent=4)
        output_path.write_text(json_data)
        print(f"\nThe output is ready")
