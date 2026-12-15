from typing import List, Dict
import re
import math
import numpy as np
from .documents_loader import Document
from .data_models import MinimalSource, MinimalSearchResults
from tqdm import tqdm


class BM25:

    def __init__(self, corpus: List[MinimalSource]):
        self.corpus: List[MinimalSource] = corpus
        self.docs: List[str] = [doc.page_content for doc in self.corpus]

    def get_scores(self, query: List[str], top_k=5, k=1.2, b=0.75) -> List[float]:
        
        scores: List[Tuple[float, int]] = [] 
        N: int = len(self.docs)
        try:
            avgdl = sum(len(doc) for doc in self.docs) / len(self.docs)
        except ZeroDivisionError:
            print(f"Error: The corpus is empty")
            exit(1)

        for doc_id, doc in enumerate(self.docs):
            score = 0 

            for term in query:  
                try:
                    score += self.idf(term, N) * self.tf(term, doc_id, k, b, avgdl)
                except ZeroDivisionError as e:
                    print(f"\nZeroDevisionError: {e}")
                    exit(1)

            scores.append((score, doc_id))

        top_k_indices: int = np.argpartition([s[0] for s in scores], -top_k)[-top_k:]       
        top_k_scores: List[Tuple[float, int]] = [scores[i] for i in top_k_indices]
        results: Tuple[float, int] = sorted(top_k_scores, reverse=True)

        return [self.corpus[i] for _, i in results]

    def inverted_index(self) -> None:

        tokens: List[List[str]] = [self.tokenizer(doc.page_content) for doc in self.corpus] 
        index: Dict[str, Dict[int, int]] = {}

        for doc_id, doc in enumerate(tqdm(tokens, desc="Indexing documents...", unit="document")):

            for term in doc:

                if term in index:
                    if doc_id in index[term]:
                        index[term][doc_id] += 1

                    else:
                        index[term].update({doc_id: 1})

                else:
                    index.update({term: {doc_id: 1}})

        self.index: Dict[str, Dict[int, int]] = index

    def tokenizer(self, text: str) -> List[str]:
        pattern = re.compile(r"[a-z0-9]+")
        return pattern.findall(text.lower())

    def tf(self, term: str, doc_id: int, k: float, b: float, avgdl: float) -> float:
        f = self.index[term][doc_id] if self.index.get(term, {}).get(doc_id) else 0
        return ((f*(k+1)) / (f + k *(1-b+b*(len(self.docs[doc_id]) / avgdl))))

    def idf(self, term: str, N) -> float:
        n: int = len(self.index[term]) if self.index.get(term) else 0 # number of documents containing the term
        return (math.log((N - n + 0.5) / (n + 0.5)))



