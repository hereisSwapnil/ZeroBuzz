"""Exporters for model_weights.json and Kotlin SemanticModelWeights.kt."""

import hashlib
import json
import os



def export_model_artifacts(
    top_features: dict[str, float],
    bias: float,
    model_json_path: str,
    kotlin_weights_path: str,
) -> str:
    """Writes model_weights.json and SemanticModelWeights.kt; returns MODEL_SIGNATURE."""
    bias = round(bias, 4)
    model_json = {
        "bias": bias,
        "threshold": 0.50,
        "features": top_features,
    }
    with open(model_json_path, "w", encoding="utf-8") as f:
        json.dump(model_json, f, indent=2)
    print(f"Model weights ({len(top_features)} informative features) saved to: {model_json_path}")

    weights_digest = hashlib.sha256(json.dumps(model_json, sort_keys=True).encode()).hexdigest()[:12]
    model_signature = weights_digest

    feature_lines = [
        f'        "{k.replace(chr(92), chr(92) * 2).replace(chr(34), chr(92) + chr(34))}" to {w}f,'
        for k, w in top_features.items()
    ]

    kotlin_code = f"""package com.zerobuzz.ml

/**
 * Auto-generated on-device classifier weights produced by ml/train.py.
 * Do not edit manually; re-run `just train` to regenerate.
 */
object SemanticModelWeights {{

    const val MODEL_SIGNATURE = "{model_signature}"
    const val BIAS = {bias:.4f}f
    const val THRESHOLD = 0.50f

    val FEATURE_WEIGHTS: Map<String, Float> = hashMapOf(
{os.linesep.join(feature_lines)}
    )
}}
"""
    os.makedirs(os.path.dirname(kotlin_weights_path), exist_ok=True)
    with open(kotlin_weights_path, "w", encoding="utf-8") as f:
        f.write(kotlin_code)
    print(f"Exported Kotlin model weights to: {kotlin_weights_path}")
    return model_signature
