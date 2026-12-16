from typing import List, Dict
import re
import math
import numpy as np
from .documents_loader import Document
from .data_models import MinimalSource, MinimalSearchResults


class BM25:

    def __init__(self, corpus: List[MinimalSource]):
        self.corpus: List[MinimalSource] = corpus
        self.docs: List[str] = [doc.page_content for doc in self.corpus]

    def get_scores(self, query: List[str], top_k=5, k=1.2, b=0.75) -> List[float]:
        
        scores: List[Tuple[float, int]] = [] 
        N: int = len(self.docs) # number of terms
        try:
            avgdl = sum(len(doc) for doc in self.docs) / len(self.docs) # average of document length
        except ZeroDivisionError:
            print(f"Error: The corpus is empty")
            exit(1)

        for doc_id, doc in enumerate(self.docs):
            score = 0 

            for term in query:  
                score += self.idf(term, N) * self.tf(term, doc_id, k, b, avgdl)

            scores.append(score)
        indices = np.argpartition(scores, -top_k)[-top_k:]
        resoults: List[MinimalSource] = [self.corpus[i] for i in sorted(indices, reverse=True)]

        return resoults ,scores
 
    def inverted_index(self) -> None:

        tokens: List[List[str]] = [self.tokenizer(doc.page_content) for doc in self.corpus] 
        index: Dict[str, Dict[int, int]] = {}

        for doc_id, doc in enumerate(tokens):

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
        pattern = re.compile(r"[a-zA-Z1-9]+")
        return pattern.findall(text.lower())

    def tf(self, term: str, doc_id: int, k: float, b: float, avgdl: float) -> float:
        f = self.index[term][doc_id] if self.index.get(term, {}).get(doc_id) else 0 
        return ((f*(k+1)) / (f + k *(1-b+b*(len(self.docs[doc_id])) / avgdl)))

    def idf(self, term: str, N) -> float:
        n: int = len(self.index[term]) if self.index.get(term) else 0 # number of docs contains the term 
        return (math.log((N - n + 0.5) / (n + 0.5)))

