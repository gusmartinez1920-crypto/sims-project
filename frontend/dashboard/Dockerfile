# Arquivo: SIMS_Project/frontend/dashboard/Dockerfile (CORRIGIDO)
# Imagem base Python leve
FROM python:3.11-slim

# Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# Copia o arquivo de requisitos e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# COPIA O CÓDIGO DA APLICAÇÃO
# Copia tudo de 'app/' para o diretório de trabalho '/app'
COPY app/ . 

# Expõe a porta padrão do Streamlit
EXPOSE 8501

# Comando de entrada: Inicia o Streamlit
# O Streamlit deve rodar o arquivo Home.py, que agora está na raiz de WORKDIR (/app)
# E o Python conseguirá resolver 'from components...'
CMD ["streamlit", "run", "Home.py"]