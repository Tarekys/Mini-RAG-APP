from enum import Enum

class LLMEnums(Enum):
     OPENAI = "OPENAI"
     COHERE = "COHERE"

class OpenAIEumns(Enum):
     # roles
     SYSTEM = "system"
     USER = "user"
     ASSISTANT = "assistant"

class CohereEumns(Enum):
     SYSTEM = "system"
     USER = "user"
     ASSISTANT = "assistant"
     DOCUMENT = "search_document"
     QUERY = "search_query"

class DocumentType(Enum):
     DOCUMENT = "document"
     QUERY = "query"