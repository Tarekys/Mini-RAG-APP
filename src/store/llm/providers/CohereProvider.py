from ..LLMInterface import LLMInterface
from ..LLMEnums import CohereEumns, DocumentType
import logging
import cohere
from typing import List, Union
from tenacity import retry, wait_exponential, stop_after_attempt

# tenacity => retry when "fail/exceeding the limit" in embedding using cohere model 

class CohereProvider(LLMInterface):
     def __init__(self, api_key: str,
                         default_input_max_char: int=1000,
                         default_output_max_tokens: int=512,
                         default_temperature: float=0.1):
     
          self.api_key = api_key
          self.default_input_max_char = default_input_max_char
          self.default_output_max_tokens = default_output_max_tokens
          self.default_temperature = default_temperature

          self.generation_model_id = None
          self.embedding_model_id = None
          self.embedding_size = None

          self.logger = logging.getLogger(__name__)

          self.client = cohere.ClientV2(api_key=self.api_key)

          self.enums = CohereEumns


     def set_generation_model(self, model_id: str):
          """ لم نضعها في متغير في الاعلى لأننا يمكننا تغيير النموذج اثناء التشغيل لنموذج آخر بحرية نستدعي الدالة هذه """
          self.generation_model_id = model_id
          
     def set_embedding_model(self, model_id: str, embedding_size: int):
          self.embedding_model_id = model_id
          self.embedding_size = embedding_size

     def process_text(self, text: str):
          return text[:self.default_input_max_char].strip()

     def generate_text(self, prompt: str, chat_history: list=[], max_tokens: int = None, temperature: float = None):
          if not self.client:
               self.logger.error("Cohere client not initialized")
               return None

          if self.generation_model_id is None:
               self.logger.error("Cohere Model not set")
               return None

          max_tokens = max_tokens if max_tokens is not None else self.default_output_max_tokens
          temperature = temperature if temperature is not None else self.default_temperature
     
          chat_history.append(     # Append the current user question to chat history
               self.construct_prompt(prompt=prompt, role=CohereEumns.USER.value)
          )
          
          response = self.client.chat(
               model=self.generation_model_id,
               messages=chat_history,
               max_tokens=max_tokens,
               temperature=temperature
          )

          if not response or not response.message.content[0].text:
               self.logger.error("No response from Cohere while generating text")
               return None

          return response.message.content[0].text

     # مطلوب تعديل السلوك بحيث يتم عم تضمين لدفعة من النصوص بدل من نص فردي باي فردي
     def embed_text(self, text: Union[str, List[str]], document_type: str = None):

          if not self.client:
               self.logger.error("Cohere client not initialized")
               return None

          if isinstance(text, str):
               text = [text]

          if not self.embedding_model_id:
               self.logger.error("Embedding model from Cohere not set")
               return None

          input_type = self.enums.DOCUMENT.value # default value document

          if document_type == DocumentType.QUERY.value:
               input_type = self.enums.QUERY.value

          # Use passed output_dimension if provided, else use self.embedding_size
          # final_output_dimension = output_dimension if output_dimension is not None else self.embedding_size

          # Internal function that applies retry logic
          @retry(wait=wait_exponential(multiplier=1, min=4, max=60), stop=stop_after_attempt(5))
          def _embed_with_retry():
               return self.client.embed(
                    texts = [self.process_text(text=t) for t in text],
                    model = self.embedding_model_id,
                    input_type = input_type,
                    output_dimension = self.embedding_size,
                    embedding_types = ["float"],
               )

          try:
               response = _embed_with_retry()
          except Exception as e:
               self.logger.error(f"Failed to get embeddings after retries: {e}")
               return None

          if not response or not response.embeddings or not response.embeddings.float:
               self.logger.error("No response from Cohere embeddings")
               return None

          return response.embeddings.float

     def construct_prompt(self, prompt: str, role: str):
          return {
               "role": role,
               "content": prompt
          }