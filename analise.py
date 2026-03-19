import mysql.connector
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# --- Conexão ---
from dotenv import load_dotenv
import os

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv('DB_HOST'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD'),
    database=os.getenv('DB_NAME')
)

df = pd.read_sql("SELECT * FROM clientes_vendas", conn)

# ============================================================
# TERMINAL
# ============================================================

print("=" * 45)
print("        ANÁLISE DE CHURN — RESUMO")
print("=" * 45)
print(f"\n Total de clientes : {len(df)}")

churn_pct = df['churn'].value_counts(normalize=True) * 100
print(f" Ficaram           : {churn_pct[0]:.1f}%")
print(f" Cancelaram        : {churn_pct[1]:.1f}%")

medias = df.groupby('churn')[['meses_contrato','valor_mensal','total_gasto']].mean()
print(f"\n Média de quem FICOU:")
print(f"   Meses de contrato : {medias.loc[0,'meses_contrato']:.1f} meses")
print(f"   Valor mensal      : R$ {medias.loc[0,'valor_mensal']:.2f}")
print(f"   Total gasto       : R$ {medias.loc[0,'total_gasto']:.2f}")
print(f"\n Média de quem CANCELOU:")
print(f"   Meses de contrato : {medias.loc[1,'meses_contrato']:.1f} meses")
print(f"   Valor mensal      : R$ {medias.loc[1,'valor_mensal']:.2f}")
print(f"   Total gasto       : R$ {medias.loc[1,'total_gasto']:.2f}")

corr = df['valor_mensal'].corr(df['churn'])
print(f"\n Correlação Valor Mensal x Churn : {corr:.4f}")
print(f" → Quem paga mais tem leve tendência a cancelar.")
print("=" * 45)

# ============================================================
# PAINEL — 3 gráficos
# ============================================================

cores = {0: '#4C9BE8', 1: '#E8604C'}
labels = {0: 'Ficou', 1: 'Cancelou'}

fig = plt.figure(figsize=(16, 5))
fig.suptitle('Dashboard de Churn — Análise de Clientes', fontsize=16, fontweight='bold', y=1.02)
gs = gridspec.GridSpec(1, 3, figure=fig, wspace=0.4)

# ----- Gráfico 1: Pizza — proporção de churn -----
ax1 = fig.add_subplot(gs[0])
valores = [churn_pct[0], churn_pct[1]]
ax1.pie(
    valores,
    labels=['Ficou', 'Cancelou'],
    colors=['#4C9BE8', '#E8604C'],
    autopct='%1.1f%%',
    startangle=90,
    wedgeprops={'edgecolor': 'white', 'linewidth': 2},
    textprops={'fontsize': 12}
)
ax1.set_title('Proporção de Churn', fontsize=13, fontweight='bold', pad=12)

# ----- Gráfico 2: Boxplot — meses de contrato por grupo -----
ax2 = fig.add_subplot(gs[1])
df['Status'] = df['churn'].map({0: 'Ficou', 1: 'Cancelou'})
sns.boxplot(
    data=df,
    x='Status',
    y='meses_contrato',
    palette={'Ficou': '#4C9BE8', 'Cancelou': '#E8604C'},
    width=0.5,
    linewidth=1.5,
    ax=ax2
)
ax2.set_title('Tempo de Contrato por Status', fontsize=13, fontweight='bold')
ax2.set_xlabel('')
ax2.set_ylabel('Meses de Contrato', fontsize=11)
ax2.grid(axis='y', linestyle='--', alpha=0.5)
sns.despine(ax=ax2)

# ----- Gráfico 3: Barras — valor mensal médio por grupo -----
ax3 = fig.add_subplot(gs[2])
medias_plot = df.groupby('Status')['valor_mensal'].mean().reset_index()
sns.barplot(
    data=medias_plot,
    x='Status',
    y='valor_mensal',
    palette={'Ficou': '#4C9BE8', 'Cancelou': '#E8604C'},
    edgecolor='white',
    linewidth=1.5,
    ax=ax3
)
ax3.set_title('Valor Mensal Médio por Status', fontsize=13, fontweight='bold')
ax3.set_xlabel('')
ax3.set_ylabel('Valor Mensal Médio (R$)', fontsize=11)
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R$ {x:.0f}'))
ax3.grid(axis='y', linestyle='--', alpha=0.5)
sns.despine(ax=ax3)

plt.tight_layout()
plt.savefig('dashboard_churn.png', dpi=150, bbox_inches='tight')
plt.show()

conn.close()