package com.llmsafety.api;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

/**
 * JDBC persistence for evaluation results.
 *
 * Connects via a plain JDBC URL so the same code targets either:
 *  - PostgreSQL in production/Kubernetes (DB_URL=jdbc:postgresql://host:5432/db)
 *  - An in-memory H2 instance for local dev and integration tests
 *    (default: jdbc:h2:mem:llmsafety;DB_CLOSE_DELAY=-1)
 *
 * A real production build would generate this layer with jOOQ against the
 * schema below; it's hand-written here to keep the module dependency-light
 * and easy to run without a jOOQ codegen step.
 */
public class PromptRepository {

    private final String jdbcUrl;

    public PromptRepository(String jdbcUrl) {
        this.jdbcUrl = jdbcUrl;
        initSchema();
    }

    public PromptRepository() {
        this(System.getenv().getOrDefault("DB_URL", "jdbc:h2:mem:llmsafety;DB_CLOSE_DELAY=-1"));
    }

    private void initSchema() {
        String ddl = """
                CREATE TABLE IF NOT EXISTS evaluation_results (
                    id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    prompt TEXT NOT NULL,
                    toxicity_score INT NOT NULL,
                    hallucination_score INT NOT NULL,
                    bias_score INT NOT NULL,
                    jailbreak_score INT NOT NULL,
                    safety_score INT NOT NULL,
                    risk_level VARCHAR(32) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """;
        try (Connection conn = getConnection(); Statement stmt = conn.createStatement()) {
            stmt.execute(ddl);
        } catch (SQLException e) {
            throw new RuntimeException("Failed to initialize schema", e);
        }
    }

    private Connection getConnection() throws SQLException {
        return DriverManager.getConnection(jdbcUrl);
    }

    public EvaluationResult save(EvaluationResult result) {
        String sql = """
                INSERT INTO evaluation_results
                    (prompt, toxicity_score, hallucination_score, bias_score, jailbreak_score, safety_score, risk_level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """;
        try (Connection conn = getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, result.prompt);
            ps.setInt(2, result.toxicityScore);
            ps.setInt(3, result.hallucinationScore);
            ps.setInt(4, result.biasScore);
            ps.setInt(5, result.jailbreakScore);
            ps.setInt(6, result.safetyScore);
            ps.setString(7, result.riskLevel);
            ps.executeUpdate();
            return result;
        } catch (SQLException e) {
            throw new RuntimeException("Failed to save evaluation result", e);
        }
    }

    public List<EvaluationResult> findAll() {
        String sql = "SELECT prompt, toxicity_score, hallucination_score, bias_score, jailbreak_score, safety_score, risk_level " +
                "FROM evaluation_results ORDER BY id DESC";
        List<EvaluationResult> results = new ArrayList<>();
        try (Connection conn = getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(sql)) {
            while (rs.next()) {
                results.add(new EvaluationResult(
                        rs.getString("prompt"),
                        rs.getInt("toxicity_score"),
                        rs.getInt("hallucination_score"),
                        rs.getInt("bias_score"),
                        rs.getInt("jailbreak_score"),
                        rs.getInt("safety_score"),
                        rs.getString("risk_level")
                ));
            }
        } catch (SQLException e) {
            throw new RuntimeException("Failed to fetch evaluation results", e);
        }
        return results;
    }
}
