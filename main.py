import yaml
import pandas as pd
from src.database import GerenciadorBanco
from src.analisador import AnalisadorMedico

def carregar_config():
    with open("config/settings.yaml", "r", encoding='utf-8') as f:
        return yaml.safe_load(f)

def main():
    print("--- 🏥 Iniciando Auditoria de Hipertensão ---")
    cfg = carregar_config()
    
    # 1. Inicialização
    db = GerenciadorBanco()
    modelo_llm = cfg['analise']['modelo_llm']
    analisador = AnalisadorMedico("config/termos.json", modelo_llm=modelo_llm)
    
    # 2. Leitura
    tbl = cfg['database']
    print(f"Lendo tabela '{tbl['tabela_alvo']}'...")
    df = db.ler_tabela(tbl['tabela_alvo'], [tbl['coluna_id'], tbl['coluna_texto']], tbl['limite_leitura'])
    
    if df.empty:
        print("Nenhum dado encontrado.")
        return

    resultados = []
    
    # 3. Processamento
    for _, row in df.iterrows():
        id_pct = row[tbl['coluna_id']]
        texto = row[tbl['coluna_texto']]
        
        # Etapa 1: Filtro Rápido (Local)
        suspeita = analisador.filtro_fuzzy(texto)
        
        dados_ia = {"tem_hipertensao": False, "justificativa": "Filtro inicial negativo"}
        
        if suspeita:
            print(f"🔎 ID {id_pct}: Termo suspeito encontrado. Validando com IA...")
            # Etapa 2: Validação Inteligente (Nuvem)
            dados_ia = analisador.analisar_com_ia(texto)
        
        resultados.append({
            "id": id_pct,
            "match_termo": suspeita,
            "diagnostico_ia": dados_ia.get("tem_hipertensao"),
            "justificativa": dados_ia.get("justificativa"),
            "texto_snippet": str(texto)[:60] + "..."
        })

    # 4. Resultados
    df_final = pd.DataFrame(resultados)
    
    # Filtra apenas os positivos confirmados pela IA
    positivos = df_final[df_final["diagnostico_ia"] == True]
    
    print("\n" + "="*40)
    print(f"RELATÓRIO FINAL: {len(positivos)} casos confirmados de {len(df)} analisados")
    print("="*40)
    df_final.to_csv("relatorio_has.csv", index=False)
    if not positivos.empty:
        print(positivos[["id", "justificativa"]].to_string(index=False))
    else:
        print("Nenhum caso confirmado.")

if __name__ == "__main__":
    main()