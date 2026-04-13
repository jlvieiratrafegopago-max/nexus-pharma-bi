import streamlit as st
import pandas as pd
import plotly.express as px

# 1. CONFIGURAÇÃO DA PÁGINA (Título na aba do navegador e layout expandido)
st.set_page_config(page_title="Venda de medicamentos: BI AVANÇADO", layout="wide")

# 2. ESTILIZAÇÃO CUSTOMIZADA (CSS para manter a identidade visual profissional)
st.markdown("""
    <style>
    .main { background-color: #f4f7fa; }
    .cover { 
        background: linear-gradient(135deg, #0984e3 0%, #2d3436 100%); 
        color: white; padding: 60px; text-align: center; border-radius: 15px; margin-bottom: 20px;
    }
    .container-box { 
        background: white; padding: 30px; border-radius: 15px; 
        box-shadow: 0 10px 25px rgba(0,0,0,0.05); margin-bottom: 30px;
    }
    .insight-box { 
        background: #e3f2fd; padding: 20px; border-radius: 8px; 
        border-left: 6px solid #0984e3; margin-top: 15px; 
    }
    .summary-box {
        background: #f8f9fa; padding: 25px; border-radius: 10px;
        border: 1px solid #dee2e6; margin-bottom: 30px;
    }
    h2 { color: #0984e3; font-weight: bold; border-bottom: 2px solid #f1f2f6; padding-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# 3. FUNÇÃO DE CARREGAMENTO DE DADOS (Com cache para performance)
@st.cache_data
def load_data():
    # Carrega o arquivo CSV enviado
    df = pd.read_csv('EDA_Industrializados_202111_sample.csv')
    # Remove registros sem princípio ativo para evitar poluição nos gráficos
    df = df.dropna(subset=['PRINCIPIO_ATIVO'])
    # Mapeia códigos numéricos de sexo para nomes legíveis
    if 'SEXO' in df.columns:
        df['SEXO_LABEL'] = df['SEXO'].map({1.0: 'Masculino', 2.0: 'Feminino'}).fillna('Não Informado')
    return df

try:
    df = load_data()

    # 4. CABEÇALHO VISUAL
    st.markdown("""
        <div class="cover">
            <h1>Venda de Medicamentos: INTELLIGENCE & ANALYTICS (Estudo para demonstração)</h1>
            <p style="font-size: 1.2em;">Especialista em Dados: <b>José Luiz Vieira</b></p>
        </div>
        """, unsafe_allow_html=True)

    # 5. RESUMO ANALÍTICO (SUMÁRIO EXECUTIVO)
    st.markdown('<div class="summary-box">', unsafe_allow_html=True)
    st.subheader("📝 Resumo Executivo da Análise")
    st.write("""
    Este dashboard apresenta uma análise profunda das vendas de medicamentos industrializados (Base ANVISA - Nov/2021). 
    Os dados revelam uma forte **concentração de mercado na região Sudeste (RJ/SP)**, com um perfil de consumo 
    predominantemente **adulto e sênior**. 
    
    Observamos que antibióticos como **Azitromicina e Amoxicilina** lideram o volume de vendas, indicando um período 
    de alta demanda por tratamentos infecciosos. O canal de prescrição é quase que inteiramente dominado pelo **CRM (Conselho Regional de Medicina)**, 
    reforçando a necessidade de estreitar relacionamentos com a classe médica para estratégias de mercado.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- SEÇÃO 1: GEOGRAFIA ---
    st.markdown('<div class="container-box">', unsafe_allow_html=True)
    st.header("1. Panorama Regional de Vendas")
    
    # Comentário: O gráfico de barras por UF mostra a capilaridade logística. 
    # KPIs à direita dão uma visão rápida do tamanho da operação.
    col_map, col_stats = st.columns([2, 1])
    
    with col_map:
        vendas_uf = df.groupby('UF_VENDA')['QTD_VENDIDA'].sum().reset_index().sort_values('QTD_VENDIDA', ascending=False)
        fig1 = px.bar(vendas_uf, x='UF_VENDA', y='QTD_VENDIDA', 
                     color='QTD_VENDIDA', color_continuous_scale='Viridis',
                     title="Total de Itens Vendidos por Estado")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col_stats:
        st.write("### Principais Indicadores (KPIs)")
        st.metric("Total Vendido (Unidades)", f"{int(df['QTD_VENDIDA'].sum()):,}")
        st.metric("Municípios com Vendas", df['MUNICIPIO_VENDA'].nunique())
        st.metric("Variedade de Fórmulas", df['PRINCIPIO_ATIVO'].nunique())
    st.markdown('</div>', unsafe_allow_html=True)

    # --- SEÇÃO 2: PERFIL DEMOGRÁFICO ---
    st.markdown('<div class="container-box">', unsafe_allow_html=True)
    st.header("2. Perfil Demográfico do Paciente")
    
    # Comentário: Aqui comparamos a idade (Histograma/Barras) com o gênero (Pizza).
    # O objetivo é entender se o produto atende mais ao público jovem, adulto ou idoso.
    col_age, col_sex = st.columns(2)

    with col_age:
        st.subheader("Distribuição por Faixa Etária")
        df_idade = df[df['IDADE'].notnull()].copy()
        bins = [0, 15, 25, 45, 65, 120]
        labels = ['0-15 (Infantil)', '15-25 (Jovem)', '25-45 (Adulto)', '45-65 (Meia Idade)', '65+ (Sênior)']
        df_idade['FAIXA_ETARIA'] = pd.cut(df_idade['IDADE'], bins=bins, labels=labels, right=False)
        
        faixa_data = df_idade['FAIXA_ETARIA'].value_counts().reindex(labels).reset_index()
        faixa_data.columns = ['Faixa_Etaria', 'Total']
        
        fig_age = px.bar(faixa_data, x='Faixa_Etaria', y='Total', color='Total', 
                         color_continuous_scale='Reds', title="Pacientes por Idade")
        st.plotly_chart(fig_age, use_container_width=True)

    with col_sex:
        st.subheader("Proporção por Gênero")
        gender_data = df['SEXO_LABEL'].value_counts().reset_index()
        gender_data.columns = ['Genero', 'Quantidade']
        
        fig_sex = px.pie(gender_data, values='Quantidade', names='Genero', hole=0.4, 
                         color_discrete_sequence=px.colors.qualitative.Pastel,
                         title="Divisão por Sexo Biológico")
        st.plotly_chart(fig_sex, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- SEÇÃO 3: ANÁLISE PRESCRITORA ---
    st.markdown('<div class="container-box">', unsafe_allow_html=True)
    st.header("3. Origem da Prescrição e Logística")
    
    # Comentário: O gráfico de barras mostra quem detém o poder da receita.
    # O funil de unidades ajuda a entender a embalagem preferida (Caixa vs Frasco).
    col_conselho, col_tipo = st.columns(2)
    
    with col_conselho:
        conselho_data = df['CONSELHO_PRESCRITOR'].value_counts().nlargest(5).reset_index()
        conselho_data.columns = ['Conselho', 'Total']
        
        fig_cons = px.bar(conselho_data, x='Conselho', y='Total', 
                         title="Maiores Órgãos Prescritores", 
                         color_discrete_sequence=['#2d3436'])
        st.plotly_chart(fig_cons, use_container_width=True)
        
    with col_tipo:
        unidade_data = df['UNIDADE_MEDIDA'].value_counts().nlargest(5).reset_index()
        unidade_data.columns = ['Unidade', 'Total']
        
        fig_uni = px.funnel(unidade_data, x='Total', y='Unidade', 
                           title="Top Formatos de Embalagem")
        st.plotly_chart(fig_uni, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- SEÇÃO 4: MARKET SHARE ---
    st.markdown('<div class="container-box">', unsafe_allow_html=True)
    st.header("4. Market Share: Top 10 Princípios Ativos")
    
    # Comentário: Este é o "Ranking de Ouro". Mostra quais substâncias geram o maior volume.
    top_principios = df.groupby('PRINCIPIO_ATIVO')['QTD_VENDIDA'].sum().nlargest(10).reset_index()
    top_principios.columns = ['Principio_Ativo', 'Vendas']
    
    fig_top = px.bar(top_principios, y='Principio_Ativo', x='Vendas', orientation='h', 
                     text_auto='.2s', color='Vendas', color_continuous_scale='Blues',
                     title="Volume de Vendas por Princípio Ativo")
    fig_top.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_top, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # RODAPÉ
    st.markdown("<div style='text-align: center; color: #636e72; padding: 40px;'>Agência Arkhos © 2024 - Sistema de Inteligência de Dados Farmacêuticos</div>", unsafe_allow_html=True)

except Exception as e:
    st.error(f"Erro ao processar dados: {e}")
    st.info("Dica: Verifique se o arquivo CSV está na mesma pasta que este script.")