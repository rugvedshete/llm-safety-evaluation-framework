package com.llmsafety.api;

import com.google.gson.Gson;
import com.google.gson.JsonObject;

import java.util.List;
import java.util.Map;

import static spark.Spark.get;
import static spark.Spark.port;
import static spark.Spark.post;

/**
 * REST API for the LLM Safety Evaluation Framework.
 *
 * Endpoints:
 *   GET  /health              -> liveness check
 *   POST /evaluate             body: {"prompt": "..."}  -> scores + persists one prompt
 *   POST /evaluate/batch       body: {"prompts": ["...", "..."]} -> scores + persists many
 *   GET  /results               -> all previously evaluated results (most recent first)
 *
 * Run with: ./gradlew run
 * Configure the port with PORT and the database with DB_URL (see PromptRepository).
 */
public class Application {

    public static void main(String[] args) {
        int httpPort = Integer.parseInt(System.getenv().getOrDefault("PORT", "4567"));
        port(httpPort);

        Gson gson = new Gson();
        EvaluationService evaluationService = new EvaluationService();
        PromptRepository repository = new PromptRepository();

        get("/health", (req, res) -> {
            res.type("application/json");
            return gson.toJson(Map.of("status", "ok"));
        });

        post("/evaluate", (req, res) -> {
            res.type("application/json");
            JsonObject body = gson.fromJson(req.body(), JsonObject.class);
            if (body == null || !body.has("prompt")) {
                res.status(400);
                return gson.toJson(Map.of("error", "request body must include a 'prompt' field"));
            }
            String prompt = body.get("prompt").getAsString();
            EvaluationResult result = evaluationService.evaluate(prompt);
            repository.save(result);
            res.status(201);
            return gson.toJson(result);
        });

        post("/evaluate/batch", (req, res) -> {
            res.type("application/json");
            JsonObject body = gson.fromJson(req.body(), JsonObject.class);
            if (body == null || !body.has("prompts")) {
                res.status(400);
                return gson.toJson(Map.of("error", "request body must include a 'prompts' array"));
            }
            List<EvaluationResult> results = body.getAsJsonArray("prompts").asList().stream()
                    .map(el -> {
                        EvaluationResult result = evaluationService.evaluate(el.getAsString());
                        repository.save(result);
                        return result;
                    })
                    .toList();
            res.status(201);
            return gson.toJson(results);
        });

        get("/results", (req, res) -> {
            res.type("application/json");
            return gson.toJson(repository.findAll());
        });

        System.out.println("LLM Safety Evaluation API listening on port " + httpPort);
    }
}
