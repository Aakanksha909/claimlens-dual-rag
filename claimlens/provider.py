"""Optional OpenAI adapter. No key means no network calls."""
import os


class OpenAIProvider:
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=os.environ['OPENAI_API_KEY'],timeout=20,max_retries=1)
        self.embedding_model = os.getenv('OPENAI_EMBEDDING_MODEL','text-embedding-3-small')
        self.model = os.getenv('OPENAI_MODEL','gpt-4o-mini')
        self.embedding_tokens = 0

    def embed(self,text):
        response = self.client.embeddings.create(model=self.embedding_model,input=text)
        self.embedding_tokens += response.usage.total_tokens if response.usage else 0
        return response.data[0].embedding

    def generate(self, messages):
        response = self.client.chat.completions.create(model=self.model,messages=messages,max_completion_tokens=650,temperature=0,response_format={'type':'json_object'})
        return response.choices[0].message.content, {'input':response.usage.prompt_tokens,'output':response.usage.completion_tokens} if response.usage else {}


def configured_provider():
    return OpenAIProvider() if os.getenv('CLAIMLENS_MODE','offline') == 'openai' else None
