# Arquivo: SIMS_Project/services/api-gateway/Dockerfile
# Usamos uma imagem base Java para aplicações Spring Boot
FROM eclipse-temurin:17-jdk-focal

# Define o diretório de trabalho
WORKDIR /app

# Argumento para o nome do arquivo JAR (será construído posteriormente)
ARG JAR_FILE=target/*.jar

# Copia o arquivo JAR de build (assumindo que você o construirá antes)
# Por enquanto, este é um placeholder. Você precisará rodar o build do Spring Boot antes.
# COPY ${JAR_FILE} app.jar

# Expõe a porta padrão do Spring Boot
EXPOSE 8080

# Comando para rodar a aplicação JAR
# CMD ["java", "-jar", "app.jar"]

# NOVO CMD TEMPORÁRIO para manter o contêiner vivo
CMD ["tail", "-f", "/dev/null"]