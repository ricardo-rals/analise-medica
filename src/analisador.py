import json
import spacy
from rapidfuzz import process, fuzz
from unidecode import unidecode
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os

load_dotenv()

class AnalisadorMedico:
    def __init__(self, caminho_json, modelo_llm):
        # Carrega Spacy apenas para tokenização (separar palavras corretamente)
        self.nlp = spacy.load("pt_core_news_sm") 
        
        # Carrega configurações e termos
        self.config, self.termos_lista = self._carregar_termos(caminho_json)
        
        # Configura IA (Gemini)
        self.llm = ChatGoogleGenerativeAI(
            model=modelo_llm,
            temperature=0, # Determinístico
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        self.chain = self._criar_prompt_chain()

    def _carregar_termos(self, caminho):
        with open(caminho, 'r', encoding='utf-8') as f:
            dados = json.load(f)
        
        # Achata a lista: junta doenças e remédios numa lista só para busca rápida
        lista_unica = dados['condicoes'] + dados['medicamentos']
        # Remove acentos para facilitar comparação
        lista_normalizada = [unidecode(t).lower() for t in lista_unica]
        
        return dados['configuracao'], lista_normalizada

    def _criar_prompt_chain(self):
        template = """
        Você é um médico auditor sênior. Analise o texto clínico abaixo.
        
        TEXTO DO PRONTUÁRIO:
        "{texto}"
        
        OBJETIVO:
        Identificar se o paciente tem diagnóstico confirmado ou tratamento ativo para HIPERTENSÃO ARTERIAL (HAS/Pressão Alta).
        
        REGRAS CRÍTICAS:
        1. Responda 'true' se o paciente tiver a doença ou tomar remédio para ela.
        2. Responda 'false' se for apenas histórico familiar (ex: "mãe hipertensa") ou se o paciente negar (ex: "nega has").
        3. Responda 'false' se for apenas uma hipótese não confirmada.

        FORMATO DE SAÍDA (Responda APENAS o JSON):
        {{
            "tem_hipertensao": true/false,
            "justificativa": "Explicação breve em 1 frase",
            "confianca": "Alta/Media/Baixa"
        }}
        """
        prompt = PromptTemplate(input_variables=["texto"], template=template)
        return prompt | self.llm

    def filtro_fuzzy(self, texto):
        """
        Retorna True se encontrar termos parecidos (Ex: 'hipertnsao' ~ 'hipertensao')
        """
        if not isinstance(texto, str): return False

        texto_limpo = unidecode(texto).lower()
        doc = self.nlp(texto_limpo)
        
        # Pega tokens maiores que 3 letras ignorando stopwords
        tokens = [t.text for t in doc if not t.is_stop and len(t.text) > 3]
        
        limite = self.config.get('limite_similaridade_fuzzy', 85)

        for token in tokens:
            # Compara cada palavra do texto com nosso dicionário
            match = process.extractOne(token, self.termos_lista, scorer=fuzz.ratio)
            if match and match[1] >= limite:
                return True # Encontrou algo suspeito
        return False

    def analisar_com_ia(self, texto):
        """
        Envia para o Gemini validar o contexto
        """
        try:
            resposta = self.chain.invoke({"texto": texto})
            conteudo = resposta.content.replace('```json', '').replace('```', '').strip()
            return json.loads(conteudo)
        except Exception as e:
            return {"tem_hipertensao": False, "justificativa": f"Erro IA: {e}", "confianca": "Erro"}