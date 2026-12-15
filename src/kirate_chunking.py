def _recursive_chuking(self, file_path, document, seperators):

        if len(document) <= self.chunk_size:
            chunk = [
                {
                    "file_path": file_path,
                    "content": document,
                    "first_character_index": self.position,
                    "last_character_index": len(document) + self.position
                }
            ]
            self.position += len(document)
            return chunk

        if len(seperators) == 0:
            hard_split = FixedSizeChunking(file_path, [document],
                                           self.chunk_size,
                                           self.overlap)
            hard_split.update_positions(
                self.position
            )
            self.position += len(document)
            return hard_split.get_chunks()

        current_seperator = seperators[0]
        smaller_seperators = seperators[1:]
        buffer = ""
        chunks = []
        splits = document.split(current_seperator)
        for split in splits:
            condidate = buffer + (current_seperator if buffer else "") + split
            if len(condidate) <= self.chunk_size:
                buffer = condidate
            else:
                if buffer:
                    chunks.extend(
                        self._recursive_chuking(file_path, buffer,
                                                smaller_seperators)
                    )
                buffer = split
        if buffer:
            chunks.extend(
                self._recursive_chuking(file_path, buffer, smaller_seperators)
                )
        return chunks
