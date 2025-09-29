import os
import fitz  # pymupdf for pdf
import docx
import csv
from sentence_transformers import SentenceTransformer
import hashlib

class DocumentProcessor:
    def __init__(self):
        # noob note: load embedding model once
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.doc_store = {}

    def process_documents(self, file_paths: list) -> None:
        """
        handle multiple file types and store embeddings
        """
        for path in file_paths:
            ext = os.path.splitext(path)[1].lower()
            text = ""

            if ext == ".pdf":
                text = self._read_pdf(path)
            elif ext == ".docx":
                text = self._read_docx(path)
            elif ext == ".txt":
                text = self._read_txt(path)
            elif ext == ".csv":
                text = self._read_csv(path)
            else:
                continue  # unsupported type

            chunks = self.dynamic_chunking(text, ext)
            embeddings = self.model.encode(chunks, batch_size=32)

            # save with hash key
            key = hashlib.md5(path.encode()).hexdigest()
            self.doc_store[key] = {"chunks": chunks, "embeddings": embeddings}

    def dynamic_chunking(self, content: str, doc_type: str) -> list:
        """
        split text based on type
        """
        chunks = []
        if doc_type == ".pdf" or doc_type == ".txt":
            # split by paragraph
            chunks = [p.strip() for p in content.split("\n\n") if p.strip()]
        elif doc_type == ".docx":
            # split by 2 sentences
            sentences = content.split(". ")
            chunk = []
            for s in sentences:
                chunk.append(s)
                if len(chunk) >= 2:
                    chunks.append(". ".join(chunk))
                    chunk = []
        elif doc_type == ".csv":
            # each row one chunk
            chunks = content.split("\n")
        return chunks

    def _read_pdf(self, path):
        text = ""
        doc = fitz.open(path)
        for page in doc:
            text += page.get_text()
        return text

    def _read_docx(self, path):
        doc = docx.Document(path)
        return "\n".join([p.text for p in doc.paragraphs])

    def _read_txt(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def _read_csv(self, path):
        rows = []
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                rows.append(", ".join(row))
        return "\n".join(rows)

