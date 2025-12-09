# Arquivo: SIMS_Project/services/toxicology-service/Dockerfile
FROM continuumio/miniconda3

WORKDIR /app

# COPIA E INSTALA AMBIENTE EM UMA ÚNICA ETAPA
COPY environment.yml .
# Use a sintaxe explícita "conda run" para garantir que a instalação seja feita corretamente.
RUN /opt/conda/bin/conda env create -f environment.yml --name toxic-env && \
    /opt/conda/bin/conda clean --all -y

# Atualiza a variável PATH para o novo ambiente
ENV CONDA_DEFAULT_ENV toxic-env
ENV PATH /opt/conda/envs/toxic-env/bin:$PATH

# ... (Restante do Dockerfile permanece o mesmo)

# Copia o código da aplicação
COPY app/ app/
COPY models_store/ models_store/

# Expõe a porta que o microsserviço usará
EXPOSE 8082

# Comando para rodar a aplicação
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8082"]