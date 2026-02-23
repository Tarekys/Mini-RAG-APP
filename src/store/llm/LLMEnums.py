from enum import Enum

class LLMEnums(Enum):
     OPENAI: "OPENAI"
     COHERE: "COHERE"

class OpenAIEumns(Enum):
     # roles
     SYSTEM: "system"
     USER: "user"
     ASSISTANT: "assistant"