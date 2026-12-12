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
        return merged_chunks                


class PythonSplitter():

    def __init__(self, chunk_size=2000, overlap_size=100) -> None:
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.separators = ["class", "def", 'if __name__ == "__main__"']

    def split_documents(self, documents: List[Document]) -> List[MinimalSource]:
        container: List[MinimalSource] = []

        for code in tqdm(documents, desc="Loading code files...", unit="code"):

            container.extend(self.merge_chunks(self.split_code(code.page_content,
                                                               self.separators,
                                                               code.metadata["source"],
                                                               0),
                                               code.metadata["source"]))
      
        return container

   # def code_splitter(self,
   #                     code: str,
   #                     sep: List[str], 
   #                     source: str,
   #                     offset: int=0) -> List[MinimalSource]:

   #     if len(code) <= self.chunk_size: # the file is already smaller than the chunk size
   #         return [MinimalSource(page_content=code,
   #                               file_path=source,
   #                               first_character_index=offset,
   #                               last_character_index=offset + len(code)-1)]

   #     chunks: List[MinimalSource] = []

   #     if not sep: # there is no separator left
   #         for i in range(0, len(code)+1, self.chunk_size):
   #             chunk = code[i:i + self.chunk_size]
   #             chunks.append(MinimalSource(page_content=chunk,
   #                                         file_path=source,
   #                                         first_character_index=i,
   #                                         last_character_index=i + self.chunk_size)) 
   #             if i + self.chunk_size >= len(code):
   #                 break
   #         return chunks

   #     end_index = len(code) - 1

   #     while end_index >= 0: # normal case

   #         pos = code[:end_index+1].rfind(sep[0])
   #         start_index = pos if pos != -1 else 0
   #         chunk = code[start_index:end_index+1]

   #         if len(chunk) > self.chunk_size:
 
   #             chunks += self.code_splitter(chunk, sep[1:], source, start_index + offset)
   #             end_index = start_index - 1

   #         else:
   #             chunks.append(MinimalSource(page_content=chunk,
   #                                         file_path=source,
   #                                         first_character_index=start_index+offset,
   #                                         last_character_index=end_index+offset))

   #             end_index = start_index - 1

   #     return chunks[::-1]

    def split_code(self,
                   code: str,
                   seps: List[str],
                   source, str,
                   offset: int=0) -> List[MinimalSource]:
     
        if  len(code) <= self.chunk_size: # the file is already smaller than the chunk size
            return [MinimalSource(page_content=code,
                                  file_path=source,
                                  first_character_index=offset,
                                  last_character_index=offset + len(code)-1)]        
        
        chunks: List[MinimalSource] = []

        if not seps:
            for i in range(0, len(code), self.chunk_size):
                chunk = code[i:i + self.chunk_size]
                chunks.append(MinimalSource(page_content=chunk,
                                            file_path=source,
                                            first_character_index=i + offset,
                                            last_character_index=i + len(chunk)  - 1 + offset))
                if i + self.chunk_size >= len(code):
                    break

            return chunks
        
        start_char = 0
        end_char = len(code) - 1
        while start_char <= len(code):

            print(f"{start_char}, {end_char}")
            pos = code.find(seps[0])
            end_char = pos - 1 if pos != -1 else end_char
            chunk = code[start_char:end_char + 1]
            print(f"chunk: {chunk}")

            if len(chunk) <= self.chunk_size:
                chunks.append(MinimalSource(page_content=chunk,
                                            file_path=source,
                                            first_character_index=offset + start_char,
                                            last_character_index=offset + end_char))
                start_char = end_char + 1

            else:
                chunks += self.split_code(chunk, seps[1:], source, start_char + offset)
                start_char = end_char + 1
        
        return chunks[::-1]
                
    def merge_chunks(self, chunks: List[MinimalSource], source: str) -> List[MinimalSource]:

        first_char = 0
        end_char = None
        new_chunk = ""
        merged_chunks = []

        for chunk in chunks:
            if len(new_chunk) + len(chunk.page_content) <= self.chunk_size:
                new_chunk += chunk.page_content
                end_char = chunk.last_character_index

            elif not new_chunk:
                merged_chunks.append(chunk)
                first_char = chunk.last_character_index + 1

            else:
                merged_chunks.append(MinimalSource(page_content=new_chunk,
                                                   file_path=source,
                                                   first_character_index=first_char,
                                                   last_character_index=end_char))
                first_char = end_char + 1

        return merged_chunks

