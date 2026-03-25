import requests
import json
import sys
import os
from datetime import datetime

def extract_bcb_data(execution_date):
    # Dicionário com os códigos das séries do Bacen
    series = {"selic": 11, "ipca": 433}
    
    # Formata a data para a API do Bacen (DD/MM/YYYY)
    dt_obj = datetime.strptime(execution_date, '%Y-%m-%d')
    data_bacen = dt_obj.strftime('%d/%m/%Y')

    for name, code in series.items():
        url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial={data_bacen}&dataFinal={data_bacen}"
        
        response = requests.get(url)
        
        if response.status_code != 200:
            print(f"⚠️ Erro na API para {name} na data {data_bacen}. Status: {response.status_code}")
            continue
            
        try:
            data = response.json()
        except json.JSONDecodeError:
            print(f"⚠️ Erro ao decodificar JSON de {name}")
            continue
        
        if isinstance(data, list) and len(data) > 0:
            # Adiciona metadados
            for record in data:
                record['serie'] = name
                record['extracted_at'] = execution_date

            output_dir = f"/opt/airflow/data/bronze/bcb/{name}/dt={execution_date}"
            os.makedirs(output_dir, exist_ok=True)
            
            file_path = f"{output_dir}/data.json"
            with open(file_path, "w") as f:
                json.dump(data, f)
                
            print(f"Dados da série {name} salvos em {file_path}")
        else:
            print(f"⏭Nenhum dado retornado para a série {name} na data {data_bacen}. Pulando...")

if __name__ == "__main__":
    exec_date = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime('%Y-%m-%d')
    extract_bcb_data(exec_date)