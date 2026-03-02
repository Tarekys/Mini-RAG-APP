from .BaseController import BaseController
from models.db_schemes.project import Project
from models.db_schemes.data_chunk import DataChunk
from store.llm.LLMEnums import DocumentType
from typing import List
import json

class NLPController(BaseController):

    def __init__(self, embedding_client, vectordb_client, generation_client, template_parser):
        super().__init__()
        self.embedding_client = embedding_client
        self.vectordb_client = vectordb_client
        self.generation_client = generation_client
        self.template_parser = template_parser

    def create_collection_name(self, project_id: str):
        return f"collection_{project_id}".strip()

    def reset_vector_db_collection(self, project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        return self.vectordb_client.delete_collection(collection_name=collection_name)

    def get_vector_db_collection_info(self, project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        info = self.vectordb_client.get_collection_info(collection_name=collection_name)

        return json.loads(
            json.dumps(info, default=lambda x: x.__dict__) # convert object to dict(json saved)
        )

    def index_into_vector_db(self, project: Project, chunks: List[DataChunk],
                             chunk_ids: List[int], do_reset: bool = False):

        # 1. get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # 2. prepare items
        texts = [c.chunk_text for c in chunks]
        metadata = [c.chunk_metadata for c in chunks]
        vectors = [
            self.embedding_client.embed_text(text=text, document_type=DocumentType.DOCUMENT.value)
            for text in texts
        ]

        # 3. create collection if not exists
        _ = self.vectordb_client.create_collection(
            collection_name=collection_name,
            embedding_size=self.embedding_client.embedding_size,
            do_rest=do_reset
        )

        # 4. insert data
        _ = self.vectordb_client.insert_many(
            collection_name=collection_name,
            texts=texts,
            vectors=vectors,
            metadata=metadata,
            record_id=chunk_ids
        )

        return True

    def search_vector_db_collection(self, project, text: str, limit: int = 5):

        # 1. get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # 2. check if collection exists
        if not self.vectordb_client.is_collection_existed(collection_name):
            return None  # Collection not found

        # 3. embed text
        vector = self.embedding_client.embed_text(text=text, document_type=DocumentType.QUERY.value)
        if not vector or len(vector) == 0:
            return False

        # 4. search
        results = self.vectordb_client.search_vector(
            collection_name=collection_name,
            vector=vector,
            limit=limit
        )
        if not results or len(results) == 0:
            return False

        return results


    def answer_rag_query(self, project: Project, text: str, limit: int = 5):

        answer, full_prompt, chat_history = None, None, None

        # step1: retrieve related documents
        retrieved_documents = self.search_vector_db_collection(
            project=project,
            text=text,
            limit=limit,
        )

        if not retrieved_documents or len(retrieved_documents) == 0:
            return answer, full_prompt, chat_history
        
        # step2: Construct LLM prompt
        system_prompt = self.template_parser.get("rag", "system_prompt")

        documents_prompts = "\n".join([
            self.template_parser.get("rag", "document_prompt", {
                    "doc_num": idx + 1,
                    "chunk_text": self.generation_client.process_text(doc.text),
            })
            for idx, doc in enumerate(retrieved_documents)
        ])

        footer_prompt = self.template_parser.get("rag", "footer_prompt", {
            "query": text
        })

        # step3: Construct Generation Client Prompts
        chat_history = [
            self.generation_client.construct_prompt(
                prompt=system_prompt,
                role=self.generation_client.enums.SYSTEM.value,
            )
        ]

        full_prompt = "\n\n".join([ documents_prompts,  footer_prompt])

        # step4: Retrieve the Answer
        answer = self.generation_client.generate_text(
            prompt=full_prompt,
            chat_history=chat_history
        )

        return answer, full_prompt, chat_history
        