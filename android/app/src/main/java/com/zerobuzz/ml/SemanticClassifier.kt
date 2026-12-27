package com.zerobuzz.ml

import org.json.JSONObject
import java.util.regex.Pattern

/**
 * On-device semantic notification classifier combining mission-critical
 * safety rules (loaded from config/classifier_rules.json) with pre-trained
 * subword logistic weights.
 */
object SemanticClassifier {

    private const val RULES_RESOURCE = "/classifier_rules.json"

    val MODEL_SIGNATURE: String
        get() = SemanticModelWeights.MODEL_SIGNATURE

    private val whitelistPatterns: List<Pattern> by lazy { loadWhitelistPatterns() }

    private val CLEAN_REGEX = Regex("[^a-z0-9\\s%]")
    private val WHITESPACE_REGEX = Regex("\\s+")

    data class Result(
        val isPromoSpam: Boolean,
        val probability: Float,
        val isWhitelisted: Boolean,
        val explanation: String
    )

    private fun loadWhitelistPatterns(): List<Pattern> {
        val stream = SemanticClassifier::class.java.getResourceAsStream(RULES_RESOURCE)
            ?: error("Missing shared rules config resource: $RULES_RESOURCE")
        val jsonText = stream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        val patternsArray = JSONObject(jsonText).getJSONArray("whitelist_patterns")
        return buildList(patternsArray.length()) {
            for (i in 0 until patternsArray.length()) {
                add(Pattern.compile(patternsArray.getString(i)))
            }
        }
    }

    fun classify(title: String, text: String): Result {
        val combined = "$title $text".trim()

        for (pattern in whitelistPatterns) {
            if (pattern.matcher(combined).find()) {
                return Result(
                    isPromoSpam = false,
                    probability = 0.0f,
                    isWhitelisted = true,
                    explanation = "Protected by mission-critical whitelist"
                )
            }
        }

        val words = combined.lowercase()
            .replace(CLEAN_REGEX, " ")
            .split(WHITESPACE_REGEX)
            .filter { it.isNotBlank() }

        val featureWeights = SemanticModelWeights.FEATURE_WEIGHTS
        val seenFeatures = HashSet<String>(words.size * 6)
        var score = SemanticModelWeights.BIAS

        for (i in words.indices) {
            val w = words[i]
            val isLongNum = w.all { it.isDigit() } && w.length >= 3
            if (!isLongNum && w.length > 2) {
                val key = "w:$w"
                if (seenFeatures.add(key)) score += featureWeights[key] ?: 0.0f
            }
            if (i < words.size - 1) {
                val wNext = words[i + 1]
                val nextLongNum = wNext.all { it.isDigit() } && wNext.length >= 3
                if (!isLongNum && !nextLongNum) {
                    val key = "bi:${w}_${wNext}"
                    if (seenFeatures.add(key)) score += featureWeights[key] ?: 0.0f
                }
            }
            if (!w.all { it.isDigit() } && w.length >= 3) {
                for (len in 3..4) {
                    if (w.length >= len) {
                        for (start in 0..(w.length - len)) {
                            val sub = w.substring(start, start + len)
                            if (!sub.all { it.isDigit() }) {
                                val key = "sub:$sub"
                                if (seenFeatures.add(key)) score += featureWeights[key] ?: 0.0f
                            }
                        }
                    }
                }
            }
        }

        val clamped = score.coerceIn(-15.0f, 15.0f)
        val prob = (1.0 / (1.0 + Math.exp(-clamped.toDouble()))).toFloat()
        val isSpam = prob >= SemanticModelWeights.THRESHOLD

        return Result(
            isPromoSpam = isSpam,
            probability = prob,
            isWhitelisted = false,
            explanation = if (isSpam) {
                "Flagged as promotional/marketing noise (p=${String.format(java.util.Locale.US, "%.2f", prob)})"
            } else {
                "Classified as legitimate notification (p=${String.format(java.util.Locale.US, "%.2f", prob)})"
            }
        )
    }
}
