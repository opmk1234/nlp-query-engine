
# handles SQL + document queries, caching, embeddings

import time
import re
from sqlalchemy import create_engine, text
from collections import OrderedDict
from .schema_discovery import SchemaDiscovery
from ..routes.ingestion import doc_processor  # shared processor

class QueryCache:
    def __init__(self, max_size=1000, ttl=300):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.ttl = ttl

    def get(self, key):
        now = time.time()
        if key in self.cache:
            value, timestamp = self.cache[key]
            if now - timestamp < self.ttl:
                return value
            else:
                del self.cache[key]
        return None

    def set(self, key, value):
        if len(self.cache) >= self.max_size:
            self.cache.popitem(last=False)
        self.cache[key] = (value, time.time())

class QueryEngine:
    def __init__(self, connection_string: str):
        # SQL engine
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)

        # schema discovery
        self.schema = SchemaDiscovery().analyze_database(connection_string)

        # cache for queries
        self.cache = QueryCache()

        # shared DocumentProcessor
        self.doc_processor = doc_processor

    def process_query(self, user_query: str) -> dict:
        """
        Determine if the query is SQL or document-based.
        """
        # check cache first
        cached = self.cache.get(user_query)
        if cached:
            return {"result": cached, "cache_hit": True}

        start = time.time()
        result = None
        query_type = "unknown"

        try:
            if self._is_sql_query(user_query):
                query_type = "sql"
                result = self._execute_sql(user_query)
            else:
                query_type = "doc"
                result = self._search_documents(user_query)
        except Exception as e:
            result = {"error": str(e)}

        duration = round(time.time() - start, 3)
        self.cache.set(user_query, result)

        return {
            "result": result,
            "query_type": query_type,
            "performance": {"time": duration},
            "cache_hit": False
        }

    def _is_sql_query(self, query: str) -> bool:
        """
        Simple SQL detection: if it starts with SELECT/WITH.
        """
        return bool(re.match(r"^\s*(select|with)\s", query.lower()))

    def _execute_sql(self, sql: str):
        """
        Execute SQL safely with a limit.
        """
        if "limit" not in sql.lower():
            sql += " LIMIT 100"
        with self.engine.connect() as conn:
            result = conn.execute(text(sql))
            return [dict(r._mapping) for r in result]

    def _search_documents(self, query: str):
        """
        Perform semantic search over uploaded documents using embeddings.
        """
        if not self.doc_processor.doc_store:
            return [{"error": "No documents uploaded"}]

        query_embedding = self.doc_processor.model.encode([query])[0]
        scores = []

        for key, data in self.doc_processor.doc_store.items():
            for idx, chunk_embedding in enumerate(data["embeddings"]):
                # cosine similarity
                score = self._cosine_similarity(query_embedding, chunk_embedding)
                scores.append({
                    "doc_key": key,
                    "chunk_index": idx,
                    "score": score,
                    "text": data["chunks"][idx]
                })

        # sort by highest score
        scores = sorted(scores, key=lambda x: x["score"], reverse=True)
        top_results = scores[:5]  # top 5 matches
        return top_results

    @staticmethod
    def _cosine_similarity(a, b):
        """
        Simple cosine similarity
        """
        import numpy as np
        a = np.array(a)
        b = np.array(b)
        if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
            return 0
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
