from .LLMEnums import LLMEnums
from .providers import OpenAIProvider, CohereProvider # من الفولدر استدعي الكلاسات

class LLMProviderFactory:
     def __init__(self, config: dict):
          self.config = config
     
     def create_provider(self, provider: str):
          
          if provider == LLMEnums.OPENAI.value:
               return OpenAIProvider(
                    api_key = self.config.OPENAI_API_KEY,
                    base_url = self.config.OPENAI_BASE_URL,
                    default_input_max_char = self.config.DEFAULT_INPUT_MAX_CHAR,
                    default_output_max_tokens = self.config.DEFAULT_OUTPUT_MAX_TOKENS,
                    default_temperature = self.config.DEFAULT_TEMPERATURE
               )

          if provider == LLMEnums.COHERE.value:
               return CohereProvider(
                    api_key = self.config.COHERE_API_KEY,
                    default_input_max_char = self.config.DEFAULT_INPUT_MAX_CHAR,
                    default_output_max_tokens = self.config.DEFAULT_OUTPUT_MAX_TOKENS,
                    default_temperature = self.config.DEFAULT_TEMPERATURE
               )

          return None