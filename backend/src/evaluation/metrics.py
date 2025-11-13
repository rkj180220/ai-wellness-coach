"""
Evaluation metrics for the wellness coach system.
"""
from typing import List, Dict, Any, Tuple
import numpy as np
from sklearn.metrics import precision_recall_fscore_support, cohen_kappa_score
from jiwer import wer, cer


def calculate_wer(reference: str, hypothesis: str) -> float:
    """
    Calculate Word Error Rate between reference and hypothesis transcripts.

    Args:
        reference: Ground truth transcript
        hypothesis: System-generated transcript

    Returns:
        WER score (lower is better)
    """
    try:
        return wer(reference, hypothesis)
    except Exception:
        return 1.0


def calculate_cer(reference: str, hypothesis: str) -> float:
    """
    Calculate Character Error Rate.

    Args:
        reference: Ground truth transcript
        hypothesis: System-generated transcript

    Returns:
        CER score (lower is better)
    """
    try:
        return cer(reference, hypothesis)
    except Exception:
        return 1.0


def evaluate_emotion_classification(
    y_true: List[str],
    y_pred: List[str],
    labels: List[str] = None,
) -> Dict[str, Any]:
    """
    Evaluate emotion classification performance.

    Args:
        y_true: True emotion labels
        y_pred: Predicted emotion labels
        labels: List of emotion label names

    Returns:
        Dictionary with precision, recall, F1 scores
    """
    if labels is None:
        labels = list(set(y_true + y_pred))

    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average='weighted', zero_division=0
    )

    # Per-class metrics
    precision_pc, recall_pc, f1_pc, support_pc = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )

    per_class_metrics = {}
    for i, label in enumerate(labels):
        per_class_metrics[label] = {
            "precision": float(precision_pc[i]),
            "recall": float(recall_pc[i]),
            "f1": float(f1_pc[i]),
            "support": int(support_pc[i]),
        }

    # Calculate accuracy
    accuracy = sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true) if y_true else 0.0

    return {
        "accuracy": accuracy,
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "per_class": per_class_metrics,
    }


def evaluate_valence_arousal(
    true_values: List[Tuple[float, float]],
    pred_values: List[Tuple[float, float]],
) -> Dict[str, float]:
    """
    Evaluate valence and arousal prediction accuracy.

    Args:
        true_values: List of (valence, arousal) tuples (ground truth)
        pred_values: List of (valence, arousal) tuples (predictions)

    Returns:
        Dictionary with MAE and RMSE for valence and arousal
    """
    true_valence = np.array([v[0] for v in true_values])
    pred_valence = np.array([v[0] for v in pred_values])
    true_arousal = np.array([v[1] for v in true_values])
    pred_arousal = np.array([v[1] for v in pred_values])

    # Mean Absolute Error
    mae_valence = np.mean(np.abs(true_valence - pred_valence))
    mae_arousal = np.mean(np.abs(true_arousal - pred_arousal))

    # Root Mean Squared Error
    rmse_valence = np.sqrt(np.mean((true_valence - pred_valence) ** 2))
    rmse_arousal = np.sqrt(np.mean((true_arousal - pred_arousal) ** 2))

    # Correlation
    corr_valence = np.corrcoef(true_valence, pred_valence)[0, 1] if len(true_valence) > 1 else 0.0
    corr_arousal = np.corrcoef(true_arousal, pred_arousal)[0, 1] if len(true_arousal) > 1 else 0.0

    return {
        "valence_mae": float(mae_valence),
        "valence_rmse": float(rmse_valence),
        "valence_correlation": float(corr_valence),
        "arousal_mae": float(mae_arousal),
        "arousal_rmse": float(rmse_arousal),
        "arousal_correlation": float(corr_arousal),
    }


def evaluate_wellness_score(
    true_scores: List[float],
    pred_scores: List[float],
) -> Dict[str, float]:
    """
    Evaluate wellness score predictions.

    Args:
        true_scores: Ground truth wellness scores (0-100)
        pred_scores: Predicted wellness scores (0-100)

    Returns:
        Dictionary with evaluation metrics
    """
    true_arr = np.array(true_scores)
    pred_arr = np.array(pred_scores)

    mae = np.mean(np.abs(true_arr - pred_arr))
    rmse = np.sqrt(np.mean((true_arr - pred_arr) ** 2))

    # Pearson correlation
    correlation = np.corrcoef(true_arr, pred_arr)[0, 1] if len(true_arr) > 1 else 0.0

    # Mean percentage error
    mape = np.mean(np.abs((true_arr - pred_arr) / (true_arr + 1e-10))) * 100

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "correlation": float(correlation),
        "mape": float(mape),
    }


def evaluate_advice_quality(
    human_ratings: List[Dict[str, int]],
) -> Dict[str, float]:
    """
    Evaluate advice quality based on human ratings.

    Args:
        human_ratings: List of dicts with keys: empathy, helpfulness, actionability (1-5)

    Returns:
        Average scores for each dimension
    """
    if not human_ratings:
        return {
            "empathy_avg": 0.0,
            "helpfulness_avg": 0.0,
            "actionability_avg": 0.0,
            "overall_avg": 0.0,
        }

    empathy_scores = [r.get("empathy", 0) for r in human_ratings]
    helpfulness_scores = [r.get("helpfulness", 0) for r in human_ratings]
    actionability_scores = [r.get("actionability", 0) for r in human_ratings]

    return {
        "empathy_avg": float(np.mean(empathy_scores)),
        "helpfulness_avg": float(np.mean(helpfulness_scores)),
        "actionability_avg": float(np.mean(actionability_scores)),
        "overall_avg": float(np.mean([
            np.mean(empathy_scores),
            np.mean(helpfulness_scores),
            np.mean(actionability_scores),
        ])),
        "num_ratings": len(human_ratings),
    }


def calculate_latency_stats(latencies: List[float]) -> Dict[str, float]:
    """
    Calculate latency statistics.

    Args:
        latencies: List of latency measurements in milliseconds

    Returns:
        Dictionary with latency statistics
    """
    if not latencies:
        return {
            "mean": 0.0,
            "median": 0.0,
            "p95": 0.0,
            "p99": 0.0,
            "min": 0.0,
            "max": 0.0,
        }

    latency_arr = np.array(latencies)

    return {
        "mean": float(np.mean(latency_arr)),
        "median": float(np.median(latency_arr)),
        "p95": float(np.percentile(latency_arr, 95)),
        "p99": float(np.percentile(latency_arr, 99)),
        "min": float(np.min(latency_arr)),
        "max": float(np.max(latency_arr)),
    }


def evaluate_consistency(
    paraphrase_pairs: List[Tuple[str, str]],
    model_outputs: List[Tuple[Dict, Dict]],
    embedding_similarity_threshold: float = 0.8,
) -> Dict[str, Any]:
    """
    Evaluate response consistency for paraphrased inputs.

    Args:
        paraphrase_pairs: List of (input1, input2) paraphrase pairs
        model_outputs: List of (output1, output2) model response pairs
        embedding_similarity_threshold: Threshold for considering outputs consistent

    Returns:
        Consistency metrics
    """
    # Simple emotion label consistency
    emotion_matches = 0
    wellness_score_diffs = []

    for (out1, out2) in model_outputs:
        # Check emotion consistency
        emotion1 = out1.get("emotion", {}).get("emotion", "")
        emotion2 = out2.get("emotion", {}).get("emotion", "")
        if emotion1 == emotion2:
            emotion_matches += 1

        # Check wellness score consistency
        score1 = out1.get("wellness_score", 50)
        score2 = out2.get("wellness_score", 50)
        wellness_score_diffs.append(abs(score1 - score2))

    total_pairs = len(model_outputs)

    return {
        "emotion_consistency": emotion_matches / total_pairs if total_pairs > 0 else 0.0,
        "wellness_score_consistency": {
            "mean_diff": float(np.mean(wellness_score_diffs)) if wellness_score_diffs else 0.0,
            "max_diff": float(np.max(wellness_score_diffs)) if wellness_score_diffs else 0.0,
        },
        "num_pairs_evaluated": total_pairs,
    }


class MetricsCollector:
    """Collector for aggregating metrics over time."""

    def __init__(self):
        self.transcription_wers = []
        self.emotion_predictions = {"true": [], "pred": []}
        self.valence_arousal_predictions = {"true": [], "pred": []}
        self.wellness_scores = {"true": [], "pred": []}
        self.latencies = {"transcription": [], "emotion": [], "habits": [], "score": [], "advice": [], "total": []}
        self.human_ratings = []

    def add_transcription_result(self, reference: str, hypothesis: str):
        """Add transcription result for WER calculation."""
        self.transcription_wers.append(calculate_wer(reference, hypothesis))

    def add_emotion_result(self, true_emotion: str, pred_emotion: str):
        """Add emotion classification result."""
        self.emotion_predictions["true"].append(true_emotion)
        self.emotion_predictions["pred"].append(pred_emotion)

    def add_latency(self, component: str, latency_ms: float):
        """Add latency measurement."""
        if component in self.latencies:
            self.latencies[component].append(latency_ms)

    def add_human_rating(self, empathy: int, helpfulness: int, actionability: int):
        """Add human rating for advice."""
        self.human_ratings.append({
            "empathy": empathy,
            "helpfulness": helpfulness,
            "actionability": actionability,
        })

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all collected metrics."""
        summary = {}

        # Transcription
        if self.transcription_wers:
            summary["transcription"] = {
                "mean_wer": float(np.mean(self.transcription_wers)),
                "median_wer": float(np.median(self.transcription_wers)),
            }

        # Emotion
        if self.emotion_predictions["true"]:
            summary["emotion"] = evaluate_emotion_classification(
                self.emotion_predictions["true"],
                self.emotion_predictions["pred"],
            )

        # Latencies
        for component, values in self.latencies.items():
            if values:
                summary[f"latency_{component}"] = calculate_latency_stats(values)

        # Advice quality
        if self.human_ratings:
            summary["advice_quality"] = evaluate_advice_quality(self.human_ratings)

        return summary

