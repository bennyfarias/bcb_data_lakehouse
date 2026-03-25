import pandas as pd
import os
from pathlib import Path

def exibir_dashboard():
    diretorio_base = Path(__file__).resolve().parent
    
    path_gold = diretorio_base / "data" / "gold" / "indicadores_macroeconomicos"
    
    path_gold_str = str(path_gold)
    
    if not os.path.exists(path_gold_str):
        print(f"⏳ Procurando em: {path_gold_str}")
        print("Os dados da camada Gold ainda não foram processados ou a pasta não existe.")
        return

    try:
        df = pd.read_parquet(path_gold_str)
        
        df = df.sort_values(by=["ano", "mes", "serie"], ascending=[False, False, True])
        
        print("\n" + "="*60)
        print(" 📊 DASHBOARD MACROECONÔMICO - BACEN (CAMADA GOLD) ")
        print("="*60 + "\n")
        
        print(df.to_string(index=False))
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"Erro ao processar a leitura: {e}")

if __name__ == "__main__":
    exibir_dashboard()