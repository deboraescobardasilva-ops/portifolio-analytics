## 📦 **Análise de Exportações Brasileiras - COMEX 2026**

**Objetivo:**

Desenvolver uma análise exploratória dos dados de exportação brasileira utilizando Python, integrando diferentes bases de referência para identificar os produtos, países, estados e portos com maior volume exportado.

🛠**Tecnologias utilizadas:**

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn

📂 **Bases utilizadas:**

**Base principal:**

Exportações COMEX 2026

**Bases auxiliares:**

- Países
- Portos
- Unidades Federativas
- NCM
- URF

**🔍 Etapa 1 - Validação dos dados**

Antes de realizar qualquer análise, foram realizadas verificações de:

- Estrutura das bases
- Cardinalidade
- Duplicidades
- Valores nulos
- 
**Principais descobertas:**

✅ co_urf identificava unicamente a tabela de portos.

✅ A tabela NCM possuía duplicidades.

✅ Nem id_produto nem NCM (SH4-SH6) eram chaves únicas.

✅ A combinação entre os campos era única.

**🧹 Etapa 2 - Tratamento dos dados**

Foram realizados:

- Padronização textual
- Remoção de acentos
- Conversão para caixa alta
- Remoção de espaços extras
  
**🔗 Etapa 3 - Construção da referência de produtos**

A base COMEX possuía códigos em nível mais detalhado do que a tabela de referência. Para permitir o relacionamento, os seguintes passos foram adotados:

**Criação dos níveis auxiliares:**

exp["NCM_SH4"]
exp["NCM_SH6"]

**Construção da tabela ponte:**

Os registros duplicados da tabela NCM foram consolidados:

tab_ponte = (
    ncm.groupby("NCM (SH4-SH6)")["produto"]
       .agg(" | ".join)
       .reset_index()
)

**Resultado:**

2523 → CIMENTO ENSACADO | CIMENTO GRANEL | CLINQUER

## **🧠 Estratégia de correspondência**

A classificação dos produtos foi realizada em duas etapas:

**Etapa 1:**

Busca pelo código SH4

**Etapa 2:**

Quando não identificado, busca pelo código SH6.

df3["produto"] = p4.fillna(p6)

Essa abordagem permitiu ampliar a cobertura da classificação sem gerar duplicidades.

**📊 Métricas criadas**

**Ticket Médio:**

tab['TICKET_MEDIO_KG_USD'] =  (tab['VALOR_EXP_USD']/tab['VOL_EXP_KG'].where(tab['VOL_EXP_KG']!=0)).fillna(0)

**Volume Exportado em Toneladas:**

tab['VOL_EXP_TON'] = (tab['VOL_EXP_KG']/1000)

**📈 Segmentação dos volumes**

Os registros foram segmentados utilizando quartis:

- q1 = tab['VOL_EXP_KG'].quantile(0.25)
- q2 = tab['VOL_EXP_KG'].quantile(0.50)
- q3 = tab['VOL_EXP_KG'].quantile(0.75)

condições = [tab['VOL_EXP_KG']<=q1, (tab['VOL_EXP_KG']>q1) & (tab['VOL_EXP_KG']<=q3), tab['VOL_EXP_KG']>q3]

valores = ['Baixo', 'Médio', 'Alto']

tab['CLASS_VOL'] = np.select(condições, valores, default = 'Não Classificado')

Distribuição obtida:

- Baixo → 25%
- Médio → 50%
- Alto → 25%

## **📉 Visualizações desenvolvidas**

**Top 15 grupos de produtos exportados:**

<img width="9214" height="4884" alt="image" src="https://github.com/user-attachments/assets/f6c4dc5a-827c-4ec8-a6cd-d4065b7fa533" />

**Top 15 países de destino:**

<img width="8863" height="4744" alt="image" src="https://github.com/user-attachments/assets/d8ab0a0b-4e60-46e5-92d2-0fef774c0257" />

**Volume exportado por UF:**

<img width="7475" height="4739" alt="image" src="https://github.com/user-attachments/assets/954adfc0-cc67-4cd3-8da2-ad93795ae26a" />

**Volume exportado por porto:**

<img width="10781" height="4739" alt="image" src="https://github.com/user-attachments/assets/e158e973-d53a-42cf-8a5e-d12872cf7f72" />

**Evolução mensal das exportações:**

<img width="7366" height="4605" alt="image" src="https://github.com/user-attachments/assets/fc91f718-57e2-4c76-8f74-4cb947b500c2" />

## **💡 Principais aprendizados:**

- Validação de cardinalidade antes de relacionar bases.
- Identificação e tratamento de duplicidades.
- Relacionamento entre dados com diferentes níveis de granularidade.
- Construção de referências para enriquecer bases de negócios.
- Segmentação estatística utilizando quartis.
- Visualização de dados com Matplotlib e Seaborn.




