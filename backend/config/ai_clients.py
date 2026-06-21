
import os
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq
import pinecone

load_dotenv()

class AIClients:
    _openai = None
    _groq = None
    _pinecone = None
    
    @staticmethod
    def get_openai():
        if AIClients._openai is None:
            AIClients._openai = OpenAI(
                api_key=os.getenv('OPENAI_API_KEY')
            )
        return AIClients._openai
    
    @staticmethod
    def get_groq():
        if AIClients._groq is None:
            AIClients._groq = Groq(
                api_key=os.getenv('GROQ_API_KEY')
            )
        return AIClients._groq
    
    @staticmethod
    def init_pinecone():
        if AIClients._pinecone is None:
            pc = pinecone.Pinecone(
                api_key=os.getenv('PINECONE_API_KEY')
            )
            AIClients._pinecone = pc.Index(
                os.getenv('PINECONE_INDEX_NAME')
            )
        return AIClients._pinecone
    
    @staticmethod
    def get_pinecone():
        return AIClients.init_pinecone()
