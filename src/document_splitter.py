from typing import List, Dict, Any
from langchain_core.documents import Document
from .data_models import MinimalSource
from tqdm import tqdm
import pprint


class RecursiveTextSplitter():
    def __init__(self,
                 chunk_size=2000,
                 overlap_size=100) -> None:
        self.chunk_size: int = chunk_size
        self.overlap_size: int = overlap_size
        self.separators: List[str] = ["\n\n", "\n", " "]

    def split_documents(self, documents: List[Document]) -> List[MinimalSource]:
        container: List[MinimalSource] = []

        for text in tqdm(documents, desc="Loading text files...", unit="file"):

            container.extend(self.text_splitter(text.page_content, self.separators, text.metadata["source"]))

        return container

    def text_splitter(self,
                      text: str,
                      sep: List[str], 
                      source: str,
                      start_index: int = 0) -> List[MinimalSource]:
        chunks = []

        # fixed size 
        index: int = 0
        for i in range(len(text)):

            if (i - index == self.chunk_size) or (i+1 == len(text)):
                chunks.append(MinimalSource(page_content=text[index: i],
                                            file_path=source,
                                            first_character_index=index,
                                            last_character_index=i-1))
                index = i
        return chunks

# RecursiveTextSplitter

#        if (len(text) <= self.chunk_size):
#            return [MinimalSource(page_content=text,
#                             file_path=source,
#                             first_character_index=start_index,
#                             last_character_index=len(text)-1)]
#
#        chunks: List[MinimalSource] = []
#        splits = text.split(sep[0])
#
#        for split in splits:
#
#            if not split:
#                continue
#
#            split = split + sep[0]
#            end_index = len(split) - 1
#            if len(split) > self.chunk_size:
#                chunks += self.text_splitter(split, sep[1:], source, start_index)
#            else:
#                chunks.append(MinimalSource(page_content=split,
#                                            file_path=source,
#                                            first_character_index=start_index,
#                                            last_character_index=end_index))
#
#            start_index = end_index + 1
#
#        # merge chunks
#        merged_chunks: List[MinimalSource] = []
#        start = 0
#        length: int = 0
#        for i, chunk in enumerate(chunks):
#            length += len(chunk.page_content)
#            if length > self.chunk_size:
#                length = 0
#                first_char = chunks[start].first_character_index   
#                end_char = chunks[i-1].last_character_index
#                content = " ".join([c.page_content for c in chunks[start:i]])
#                merged_chunks.append(MinimalSource(page_content=content,
#                                                   file_path=source,
#                                                   first_character_index=first_char,
#                                                   last_character_index=end_char))
#                start = i 
#        
#        return merged_chunks                


class PythonSplitter():

    def __init__(self, chunk_size=2000, overlap_size=100) -> None:
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.separators = ["\nclass ", "\ndef ", "\n\tdef ", "\n\n", "\n", " "]

    def split_documents(self, documents: List[Document]) -> List[MinimalSource]:
        container: List[MinimalSource] = []

        for code in tqdm(documents, desc="Loading code files...", unit="code"):

            container.extend(self.merge_chunks(self.code_splitter(code.page_content,
                                                                  self.separators,
                                                                  code.metadata["source"]),
                                               code.metadata["source"])) 

        return container

    def code_splitter(self,
                        code: str,
                        sep: List[str], 
                        source: str,
                        offset: int=0) -> List[MinimalSource]:

        if len(code) <= self.chunk_size: # the file is already smaller than the chunk size
            return [MinimalSource(page_content=code,
                                  file_path=source,
                                  first_character_index=offset,
                                  last_character_index=offset + len(code)-1)]

        chunks: List[MinimalSource] = []

        if not sep: # there is no separator left
            for i in range(0, len(code)+1, self.chunk_size):
                chunk = code[i:i + self.chunk_size + 1]
                chunks.append(MinimalSource(page_content=chunk,
                                            file_path=source,
                                            first_character_index=offset + i,
                                            last_character_index=offset + i + len(chunk) - 1)) 
                if i + self.chunk_size >= len(code):
                    break

            return chunks

        # normal case where there is sep and the length of code is greater than chunk size
        splits = code.split(sep[0])
        start = 0
        end = 0
        cs = self.chunk_size

        for split in splits:

            if not split.strip():
                continue

            split = sep[0] + split if chunks else split
            
            if len(split) <= cs:
                chunks += self.code_splitter(split, sep, source, start + offset)
                
            else:
                chunks += self.code_splitter(split, sep[1:], source, start + offset)

            start += len(split)  
        
        return chunks

    def merge_chunks(self, chunks: List[MinimalSource], source: str) -> List[MinimalSource]:
        
        start = chunks[0].first_character_index
        end_char = chunks[0].last_character_index
        buffer = ""
        merged_chunks = []

        for chunk in chunks:

            if len(chunk.page_content) >= self.chunk_size:

                if buffer:
                    merged_chunks.append(MinimalSource(
                         page_content=buffer,
                         file_path=source,
                         first_character_index=start,
                         last_character_index=end_char
                    ))
                    buffer = "" 

                merged_chunks.append(chunk)
                start = chunk.last_character_index + 1
            
            elif len(buffer) + len(chunk.page_content) <= self.chunk_size:
                buffer += chunk.page_content
                end_char = chunk.last_character_index

            else:
                merged_chunks.append(MinimalSource(page_content=buffer,
                                                   file_path=source,
                                                   first_character_index=start,
                                                   last_character_index=end_char))
                start = end_char + 1
                buffer = chunk.page_content
                end_char = chunk.last_character_index

        if buffer:
           
            merged_chunks.append(MinimalSource(page_content=buffer,
                                               file_path=source,
                                               first_character_index=start,
                                               last_character_index=end_char)) 

        return merged_chunks

