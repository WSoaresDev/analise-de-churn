import mysql.connector
import random

from dotenv import load_dotenv
import os

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv('DB_HOST'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD'),
    database=os.getenv('DB_NAME')
)
cursor = conn.cursor()

random.seed(42)

dados = []
for _ in range(500):
    idade           = random.randint(18, 70)
    meses_contrato  = random.randint(1, 60)
    valor_mensal    = round(random.uniform(50, 300), 2)
    total_gasto     = round(valor_mensal * meses_contrato, 2)
    suporte_premium = random.randint(0, 1)
    churn = 1 if (meses_contrato < 12 and valor_mensal > 200) else random.randint(0, 1)
    dados.append((idade, meses_contrato, valor_mensal, total_gasto, suporte_premium, churn))

sql = """INSERT INTO clientes_vendas
         (idade, meses_contrato, valor_mensal, total_gasto, suporte_premium, churn)
         VALUES (%s, %s, %s, %s, %s, %s)"""

cursor.executemany(sql, dados)
conn.commit()

print(f"{cursor.rowcount} linhas inseridas com sucesso!")
conn.close()