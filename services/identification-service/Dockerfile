# Arquivo: SIMS_Project/services/identification-service/Dockerfile
# Usamos uma imagem base Python slim para menor tamanho
FROM python:3.11-slim

# Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# Copia o arquivo de requisitos e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY app/ app/

# Expõe a porta que o microsserviço usará
EXPOSE 8081

# Comando para rodar a aplicação usando uvicorn (servidor ASGI para FastAPI)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8081"]