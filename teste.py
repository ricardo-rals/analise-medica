import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Erro: API Key não encontrada no arquivo .env")
else:
    print(f"🔑 Chave encontrada: {api_key[:5]}...")
    genai.configure(api_key=api_key)

    print("\n🔎 Buscando modelos disponíveis...")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f" - {m.name}")
    except Exception as e:
        print(f"❌ Erro ao listar: {e}")