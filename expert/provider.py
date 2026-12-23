"""Reuse the existing HTTP transport for the session provider."""
import json, os
from .research import request

class OpenAIProvider:
    def __init__(self,model="gpt-4.1",key=None,transport=request):
        self.key=key or os.environ.get("OPENAI_API_KEY")
        if not self.key: raise ValueError("OPENAI_API_KEY required")
        self.model=model
        self.transport=transport
    def __call__(self,prompt,data):
        response=self.transport("https://api.openai.com/v1/responses",self.key,{"model":self.model,"instructions":prompt,"input":json.dumps(data,ensure_ascii=False),"store":False})
        if response.get("status")!="completed": raise ValueError("Incomplete OpenAI response")
        text="".join(p["text"] for item in response.get("output",[]) if item.get("type")=="message" for p in item.get("content",[]) if p.get("type")=="output_text")
        if not text.strip(): raise ValueError("Empty OpenAI response")
        return text
