# --- Build stage ---
FROM gradle:8.10-jdk21 AS build
WORKDIR /app
COPY build.gradle settings.gradle ./
COPY src ./src
# installDist bundles the app + all runtime dependencies + a launch script
# under build/install/, avoiding the need for a separate shadow/fat-jar plugin.
RUN gradle installDist -x test --no-daemon

# --- Run stage ---
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
COPY --from=build /app/build/install/llm-safety-eval-api/ ./
ENV PORT=4567
EXPOSE 4567
ENTRYPOINT ["./bin/llm-safety-eval-api"]
