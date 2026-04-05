from ..LLMInterface import LLMInterface
from ..LLMEnums import OpenAIEumns
from openai import OpenAI
import logging
from typing import List, Union

class OpenAIProvider(LLMInterface):
     def __init__(self, api_key: str, base_url:str,
                         default_input_max_char: int=1000,
                         default_output_max_tokens: int=512,
                         default_temperature: float=0.1):
                         
          self.api_key = api_key
          self.base_url = base_url
          self.default_input_max_char = default_input_max_char
          self.default_output_max_tokens = default_output_max_tokens
          self.default_temperature = default_temperature

          self.generation_model_id = None
          self.embedding_model_id = None
          self.embedding_size = None

          self.client = OpenAI(
               api_key=self.api_key,
               base_url= self.base_url if self.base_url and len(self.base_url.strip()) > 0 else None
          )

          self.enums = OpenAIEumns
          
          self.logger = logging.getLogger(__name__)

     def set_generation_model(self, model_id: str):
          """ لم نضعها في متغير في الاعلى لأننا يمكننا تغيير النموذج اثناء التشغيل لنموذج آخر بحرية نستدعي الدالة هذه """
          self.generation_model_id = model_id
          
     def set_embedding_model(self, model_id: str, embedding_size: int):
          self.embedding_model_id = model_id
          self.embedding_size = embedding_size

     def process_text(self, text: str):
          return text[:self.default_input_max_char].strip()

     def generate_text(self, prompt: str, chat_history: list=[], max_tokens: int=None, temperature: float = None):
          
          if not self.client:
               self.logger.error("OpenAI client not initialized")
               return None

          if self.generation_model_id is None:
               self.logger.error("OpenAI Model not set")
               return None

          max_tokens = max_tokens if max_tokens is not None else self.default_output_max_tokens
          temperature = temperature if temperature is not None else self.default_temperature
          
          # at least it should contain the current user question as a chat history
          chat_history.append(
               self.construct_prompt(prompt = prompt, role = self.enums.USER.value)
          )

          response = self.client.chat.completions.create(
               model=self.generation_model_id,
               messages=chat_history,
               max_tokens=max_tokens,
               temperature=temperature
          )

          if not response or not response.choices or len(response.choices) == 0 or not response.choices[0].message:
               self.logger.error("No response from OpenAI")
               return None
          
          return response.choices[0].message.content
          

     def embed_text(self, text: Union[str, List[str]], document_type: str= None):
          """ لازم نعمل تحقق دائماً عند التعامل مع طرف ثالث like APIs from any platform
              -> بس في تطبيقي لن استخدم نموذج تضمين من OpenAI
          """
          if not self.client:
               self.logger.error("OpenAI client not initialized")
               return None

          if isinstance(text, str):
               text = [text]

          if not self.embedding_model_id:
               self.logger.error("Embedding model from OpenAI not set")
               return None
          
          response = self.client.embeddings.create(
               model=self.embedding_model_id,
               input=text,
               encoding_format="float"
          )
          if not response or not response.data or len( response.data) ==0 or not response.data[0].embedding:
               self.logger.error("No response from OpenAI embeddings")
               return None

          return [rec.embedding for rec in response.data]
     
     def construct_prompt(self, prompt: str, role: str):
          return{
               "role": role,
               "content": prompt
          }
     
