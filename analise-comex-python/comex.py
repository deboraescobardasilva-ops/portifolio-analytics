# -*- coding: utf-8 -*-
"""
Created on Mon Nov 23 18:41:44 2026

@author: Debora Escobar
"""

# %% Importar Bibliotecas:
    
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import unidecode

# %% Importar Bases de Dados:
    
exp = pd.read_csv(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\EXP_2026.csv", sep = ";")
co_urf = pd.read_excel(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\REFERENCIAS.xlsx", sheet_name="co_urf_id_porto")
porto = pd.read_excel(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\REFERENCIAS.xlsx", sheet_name="portos")
paises = pd.read_excel(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\REFERENCIAS.xlsx", sheet_name="paises")
ncm = pd.read_excel(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\REFERENCIAS.xlsx", sheet_name="NCM")
sg_uf = pd.read_excel(r"C:\Users\Debora Escobar\Python\Projetos em Python\Projeto 9 - Case Comex\data\REFERENCIAS.xlsx", sheet_name="sg_uf_ncm")

# %% Verificação:
    
exp.shape
exp.info()
porto.info()
co_urf.info()
ncm.info()
paises.info()
sg_uf.info()

exp.describe()

# Chaves

print(len(co_urf), co_urf['co_urf'].nunique())
print(len(co_urf), co_urf['id_porto'].nunique()) # Chave para merge é o co_urf
print(len(ncm), ncm['id_produto'].nunique()) # Não é chave única
print(len(ncm), ncm['NCM (SH4-SH6)'].nunique()) # Não é chave única
print(len(paises), paises['co_pais'].nunique())
print(len(porto),porto['id_porto'].nunique() )
print(len(sg_uf), sg_uf['co_uf'].nunique())

# %% Duplicidades:
    
exp.duplicated().sum()
co_urf.duplicated().sum()    
ncm.duplicated().sum()
ncm['NCM (SH4-SH6)'].duplicated().sum()  
ncm['id_produto'].duplicated().sum()
ncm.duplicated(subset = ['id_produto','NCM (SH4-SH6)']).sum()
sg_uf.duplicated().sum()
porto.duplicated().sum()
paises.duplicated().sum()

# %% Nulos:
    
exp.isnull().sum()
porto.isnull().sum()
paises.isnull().sum()
ncm.isnull().sum()
sg_uf.isnull().sum()
co_urf.isnull().sum()

# %% Ajustes:
    
#Paises, Estados, Portos

paises['pais'] = paises['pais'].apply(unidecode.unidecode).str.upper().str.strip()
sg_uf['estado'] = sg_uf['estado'].apply(unidecode.unidecode).str.upper().str.strip()
porto['porto'] = porto['porto'].apply(unidecode.unidecode).str.upper().str.strip()
ncm['produto'] = ncm['produto'].apply(unidecode.unidecode).str.upper().str.strip()

#Padronização NCM:
    
exp["NCM_SH4"] = exp["CO_NCM"].astype(str).str.zfill(8).str[:4]
exp["NCM_SH6"] = exp["CO_NCM"].astype(str).str.zfill(8).str[:6]

# %% Normalização dos produtos:
    
tab_ponte = ncm.groupby("NCM (SH4-SH6)")["produto"].agg(" | ".join).reset_index()
tab_ponte["NCM (SH4-SH6)"]  = tab_ponte["NCM (SH4-SH6)"].astype(str).str.strip()
mapa_ncm = tab_ponte.set_index("NCM (SH4-SH6)")["produto"]

tab_ponte.info()

# %% Merge

df = exp.merge(paises, left_on = 'CO_PAIS',  right_on = 'co_pais', how = 'left')
df1 = df.merge(co_urf, left_on = 'CO_URF',  right_on = 'co_urf', how = 'left')
df2 = df1.merge(porto, on = 'id_porto', how = 'left')
df3 = df2.merge(sg_uf, left_on = 'SG_UF_NCM',  right_on = 'sg_uf_ncm', how = 'left')

p4 = df3[["NCM_SH4"]].merge(tab_ponte, left_on = "NCM_SH4", right_on = "NCM (SH4-SH6)", how = 'left')["produto"]
p6 = df3[["NCM_SH6"]].merge(tab_ponte, left_on = "NCM_SH6", right_on = "NCM (SH4-SH6)", how = 'left')["produto"]

df3["produto"] = p4.fillna(p6)

exp.info()
tab_ponte.info()


# %% Agregar

tab = df3.groupby(['CO_MES','SG_UF_NCM', 'estado', 'porto', 'pais', 'produto']).agg(VOL_EXP_KG =('KG_LIQUIDO', 'sum'),
                                                                VALOR_EXP_USD = ('VL_FOB', 'sum')).reset_index()

# %% Ajustar e Renomear colunas:
    
tab.columns = tab.columns.str.upper() #Patronização do título das colunas
tab = tab.rename(columns = {'CO_MES':'MES', 'SG_UF_NCM':'UF_ORIGEM', 'ESTADO':'ESTADO_ORIGEM', 'PAIS':'PAIS_DESTINO'})

tab["PRODUTO"] = tab["PRODUTO"].replace("nan", "Não Identificado")

print(type(tab))
print(tab.columns.tolist())

# %% Métricas:
    
tab['TICKET_MEDIO_KG_USD'] =  (tab['VALOR_EXP_USD']/tab['VOL_EXP_KG'].where(tab['VOL_EXP_KG']!=0)).fillna(0)
tab['VOL_EXP_TON'] = (tab['VOL_EXP_KG']/1000)

meses = {
    1: "jan", 2: "fev", 3: "mar", 4: "abr",
    5: "mai", 6: "jun", 7: "jul", 8: "ago",
    9: "set", 10: "out", 11: "nov", 12: "dez"
}

tab["MES"] = tab["MES"].map(meses)

tab['MES'] = tab['MES'].apply(unidecode.unidecode).str.upper().str.strip()


# %% Segmentação: 
    
q1 = tab['VOL_EXP_KG'].quantile(0.25)
q2 = tab['VOL_EXP_KG'].quantile(0.50)
q3 = tab['VOL_EXP_KG'].quantile(0.75)

condições = [tab['VOL_EXP_KG']<=q1, (tab['VOL_EXP_KG']>q1) & (tab['VOL_EXP_KG']<=q3), tab['VOL_EXP_KG']>q3]
valores = ['Baixo', 'Médio', 'Alto']

tab['CLASS_VOL'] = np.select(condições, valores, default = 'Não Classificado')

tab['CLASS_VOL'] = tab['CLASS_VOL'].apply(unidecode.unidecode).str.upper().str.strip()

#Validação:
    
tab['CLASS_VOL'].value_counts()

tab['CLASS_VOL'].value_counts(normalize=True)*100

# %% Reordenando colunas:
    
colunas = tab.columns.tolist()
colunas.remove("VOL_EXP_TON")
posicao = colunas.index("VOL_EXP_KG")+1
colunas.insert(posicao, "VOL_EXP_TON")

tab = tab[colunas]

# %% Exportação para cvs:
    
output_final = tab.to_csv(r"C:\Users\Debora Escobar\Python\Case Rumo\output\output_final.csv", index = False, sep = ";", decimal = ",")

# %% Gráficos:
    
#Volume por Produto
    
vol_produto = (tab.groupby("PRODUTO", as_index=False)["VOL_EXP_TON"]
                   .sum()
                   .sort_values("VOL_EXP_TON", ascending=False)
                   .head(15))

vol_produto['PRODUTO_GRAF'] = vol_produto['PRODUTO'].replace({
    'GASOLINA | GRANEL LIQUIDO (GENERICO) | OLEO DIESEL | QUIMICOS':
    'COMBUSTÍVEIS E QUÍMICOS'
})

plt.figure(figsize=(15,9), dpi = 600)
ax = sns.barplot(data=vol_produto,y="PRODUTO_GRAF", x= "VOL_EXP_TON", hue="PRODUTO",
                   palette= 'viridis', legend=False)

# Valores em milhões: 
for container in ax.containers:
    labels = [f'{v/1e6:.1f} M' for v in container.datavalues]
    ax.bar_label(container, labels=labels, padding=3,size=13)


plt.title("Top 15 Grupos de Produtos por Volume Exportado(Ton)", fontsize=18, pad = 22)
plt.ylabel("")
plt.xlabel("Volume Exportado (Ton)", fontsize=13)
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.show()

#Volume por pais:

vol_pais = (tab.groupby("PAIS_DESTINO", as_index=False)["VOL_EXP_TON"]
                   .sum()
                   .sort_values("VOL_EXP_TON", ascending=False)
                   .head(15))

plt.figure(figsize=(15,9), dpi = 600)
ax = sns.barplot(data=vol_pais, y="PAIS_DESTINO", x= "VOL_EXP_TON", hue="PAIS_DESTINO",
                   palette='viridis', legend=False)

# Valores em milhões: 
for container in ax.containers:
    labels = [f'{v/1e6:.1f} M' for v in container.datavalues]
    ax.bar_label(container, labels=labels, padding=3,size=13)
    
plt.title("Top 15 Países por Volume Exportado(Ton)", fontsize=16)
plt.xlabel("Volume Exportado (Ton)", fontsize=13)
plt.ylabel("")
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.show()

#Volume por UF_ORIGEM:

vol_uf = (tab.groupby("UF_ORIGEM", as_index=False)["VOL_EXP_TON"]
                   .sum()
                   .sort_values("VOL_EXP_TON", ascending=False)
                   )

plt.figure(figsize=(15,9), dpi = 600)
ax = sns.barplot(data=vol_uf, y="UF_ORIGEM", x= "VOL_EXP_TON", hue="UF_ORIGEM",
                   palette='viridis', legend=False)

# Valores em milhões: 
for container in ax.containers:
    labels = [f'{v/1e6:.1f} M' for v in container.datavalues]
    ax.bar_label(container, labels=labels, padding=3,size=13)
    
plt.title("Volume exportado por UF", fontsize=16)
plt.xlabel("Volume Exportado (Ton)", fontsize=13)
plt.ylabel("")
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.show()

#Volume por Mes:
    
ordem_meses = ["jan", "fev", "mar", "abr", "mai", "jun",
    "jul", "ago", "set", "out", "nov", "dez"]

vol_mes = (
    tab.groupby("MES", as_index=False)["VOL_EXP_TON"]
       .sum()
)

vol_mes["MES"] = pd.Categorical(
    vol_mes["MES"].str.lower(),
    categories=ordem_meses,
    ordered=True
)

vol_mes = vol_mes.sort_values("MES")
vol_mes = vol_mes[~vol_mes["MES"].isin(["nov", "dez"])]

plt.figure(figsize=(15, 9), dpi=600)

ax = sns.barplot(
    data=vol_mes,
    y="VOL_EXP_TON",
    x="MES",
    order=ordem_meses[:10],
    color="firebrick"
)

# Valores em milhões: 
for container in ax.containers:
    labels = [f'{v/1e6:.1f} M' for v in container.datavalues]
    ax.bar_label(container, labels=labels, padding=3,size=16)

plt.title("Volume exportado (ton) por Mês em 2026", fontsize=16)
plt.xlabel("")
plt.ylabel("Volume exportado (ton)", fontsize=13)
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.show()

#Volume por Porto:
    
vol_porto = (tab.groupby("PORTO", as_index=False)["VOL_EXP_TON"]
                   .sum()
                   .sort_values("VOL_EXP_TON", ascending=False).head(15)
                   )

plt.figure(figsize=(15,9), dpi = 600)
ax = sns.barplot(data=vol_porto, y="PORTO", x= "VOL_EXP_TON", hue="PORTO",
                   palette='viridis', legend=False)
 
# Valores em milhões: 
for container in ax.containers:
    labels = [f'{v/1e6:.1f} M' for v in container.datavalues]
    ax.bar_label(container, labels=labels, padding=3,size=16)
    
plt.title("Volume exportado (ton) por Porto", fontsize=16)
plt.xlabel("Volume Exportado (Ton)", fontsize=13)
plt.ylabel("")
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.show()


    



                                                                
