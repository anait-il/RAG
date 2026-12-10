from typing import List, Dict, Any
from langchain_core.documents import Document
from .data_models import MinimalSource
from tqdm import tqdm

class RecursiveTextSplitter():
    def __init__(self,
                 chunk_size=2000,
                 overlap_size=100) -> None:
        self.chunk_size: int = chunk_size
        self.overlap_size: int = overlap_size
        self.separators: List[str] = ["\n\n", "\n", " "]

    def split_documents(self, documents: List[Document]) -> List[MinimalSource]:
        container: List[MinimalSource] = []

        for text in documents:
            container.extend(self.text_splitter(text.page_content, self.separators, text.metadata["source"]))

        return container

    def text_splitter(self,
                      text: str,
                      sep: List[str], 
                      source: str,
                      start_index: int = 0) -> List[MinimalSource]:
        chunks = []

        # fixed size 

        index: int = -1
        for i in range(len(text)):
            index += 1
            if index == self.chunk_size or (i+1 == len(text)):
                chunks.append(MinimalSource(page_content=text[i-index: i],
                                            file_path=source,
                                            first_character_index=i-index,
                                            last_character_index=i))
                index = 0

       return chunks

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
#                start = i class PythonSplitter():


    def __init__(self, chunk_size=2000, overlap_size=100) -> None:
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.separators = ["class", "def", 'if __name__ == "__main__"']

    def split_documents(self, documents: List[Document]) -> List[MinimalSource]:
        container: List[MinimalSource] = []

        for code in documents:

            container.extend(self.merge_chunks(self.code_splitter(code.page_content,
                                                                  self.separators,
                                                                  code.metadata["source"])[::-1],
                                               code.metadata["source"]))
        for i in container:
            print(len(i.page_content) - 1  == i.last_character_index - i.first_character_index)

        return container
   
    def code_splitter(self,
                        code: str,
                        sep: List[str], 
                        source: str) -> List[MinimalSource]:

        if (len(code) <= self.chunk_size):
            return [MinimalSource(page_content=code,
                                  file_path=source,
                                  first_character_index=0,
                                  last_character_index=len(code)-1)]

        chunks: List[int] = []
        if not chunks:
            end_index = len(code) - 1

        if not sep: # there is no separator left
            for i in range(0, len(code)+1, self.chunk_size):
                chunk = code[i:i + self.chunk_size]
                chunks.append(MinimalSource(page_content=chunk,
                                            file_path=source,
                                            first_character_index=offset + i,
                                            last_character_index=offset + (i + len(chunk) - 1))) 
                if i + self.chunk_size >= len(code):
                    break

            return chunks[::-1]

        end_index = len(code) - 1

        while end_index >= 0: # normal case

            pos = code.rfind(sep[0], 0, end_index)
            start_index = pos if pos != -1 else 0
            chunk = code[start_index:end_index+1] 
            if len(chunk) > self.chunk_size:
                if len(sep) == 1:
                    start_index = end_index - self.chunk_size
                    chunks.append(MinimalSource(page_content=code[start_index:end_index],
                                                file_path=source,
                                                first_character_index=start_index,
                                                last_character_index=end_index))
                    end_index = start_index - 1

                else:
                    chunks += self.code_splitter(chunk, sep[1:], source)

            else:
                chunks.append(MinimalSource(page_content=chunk,
                                            file_path=source,
                                            first_character_index=start_index,
                                            last_character_index=end_index))

            end_index = start_index - 1

        return chunks

    def merge_chunks(self, chunks: List[MinimalSource], source: str) -> List[MinimalSource]:
        
        first_char = chunks[0].first_character_index
        end_char = chunks[0].last_character_index
        new_chunk = ""
        merged_chunks = []

        for chunk in chunks:
            if len(chunk.page_content) >= self.chunk_size:
                if new_chunk:
                    merged_chunks.append(MinimalSource(page_content=new_chunk,
                                                       file_path=source,
                                                       first_character_index=first_char,
                                                       last_character_index=end_char))
                    new_chunk = ""
                merged_chunks.append(chunk) 
                
            elif len(new_chunk) + len(chunk.page_content) <= self.chunk_size:
                if not new_chunk:
                    first_char = chunk.first_character_index
                new_chunk += chunk.page_content
                end_char = chunk.last_character_index

            else:
                merged_chunks.append(MinimalSource(page_content=new_chunk,
                                                   file_path=source,
                                                   first_character_index=first_char,
                                                   last_character_index=end_char))
                new_chunk = chunk.page_content
                first_char = chunk.first_character_index
                end_char = chunk.last_character_index

        if new_chunk:
            merged_chunks.append(MinimalSource(page_content=new_chunk,
                                               file_path=source,
                                               first_character_index=first_char,
                                               last_character_index=end_char))

        return merged_chunks

