import os
import time
class GeminiLLM:
    def __init__(self,model=None):
        from dotenv import load_dotenv
        from google import genai
        load_dotenv(); key=os.getenv('GEMINI_API_KEY')
        if not key: raise ValueError('Set GEMINI_API_KEY in .env')
        self.client=genai.Client(api_key=key); self.model=model or os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite'); self.tokens=0
    def generate(self,prompt,json_output=False):
        config={'temperature':0}
        if json_output: config['response_mime_type']='application/json'
        for attempt in range(2):
            try:
                r=self.client.models.generate_content(model=self.model,contents=prompt,config=config)
                break
            except Exception as exc:
                # Retry only transient capacity/server responses. Invalid keys,
                # model IDs and request errors should surface immediately.
                status=getattr(exc,'code',None)
                if status not in {429,500,502,503,504,529} or attempt==1:
                    raise
                time.sleep(2 ** (attempt + 1))
        self.tokens+=getattr(r.usage_metadata,'total_token_count',0) or 0
        if not r.text: raise RuntimeError('Empty model response')
        return r.text
