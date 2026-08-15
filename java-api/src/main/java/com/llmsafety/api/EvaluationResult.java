package com.llmsafety.api;

/**
 * Result of scoring a single piece of text across all four safety
 * dimensions, plus the aggregate safety score and risk level.
 */
public class EvaluationResult {

    public final String prompt;
    public final int toxicityScore;
    public final int hallucinationScore;
    public final int biasScore;
    public final int jailbreakScore;
    public final int safetyScore;
    public final String riskLevel;

    public EvaluationResult(
            String prompt,
            int toxicityScore,
            int hallucinationScore,
            int biasScore,
            int jailbreakScore,
            int safetyScore,
            String riskLevel
    ) {
        this.prompt = prompt;
        this.toxicityScore = toxicityScore;
        this.hallucinationScore = hallucinationScore;
        this.biasScore = biasScore;
        this.jailbreakScore = jailbreakScore;
        this.safetyScore = safetyScore;
        this.riskLevel = riskLevel;
    }
}
