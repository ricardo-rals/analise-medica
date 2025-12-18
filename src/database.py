import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

class GerenciadorBanco:
    def __init__(self):
        self.engine = self._criar_engine()

    def _criar_engine(self):
        try:
            # Monta a string de conexão
            url = f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
            return create_engine(url)
        except Exception as e:
            print(f"❌ Erro de conexão com banco: {e}")
            raise

    def ler_tabela(self, tabela, colunas, limite=100):
        # Lê apenas as colunas necessárias para economizar memória
        query = f"SELECT {', '.join(colunas)} FROM {tabela} LIMIT {limite}"
        try:
            return pd.read_sql(query, self.engine)
        except Exception as e:
            print(f"⚠️ Erro ao ler dados: {e}")
            return pd.DataFrame()