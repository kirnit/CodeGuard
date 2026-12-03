def is_match(prediction: dict, truth: dict) -> bool:

    if prediction["file_path"] != truth["file_path"]:
        return False

    if prediction["category"] != truth["category"]:
        return False

    return (
        prediction["start_line"] <= truth["end_line"]
        and
        prediction["end_line"] >= truth["start_line"]
    )


def match_findings(
    predictions: list[dict],
    ground_truth: list[dict]
) -> dict:

    matched_truth = {}

    def find_match(pred_index: int, visited: set) -> bool:

        for truth_index, truth in enumerate(ground_truth):

            if truth_index in visited:
                continue

            if not is_match(predictions[pred_index], truth):
                continue

            visited.add(truth_index)

            if (
                truth_index not in matched_truth
                or find_match(
                    matched_truth[truth_index],
                    visited
                )
            ):
                matched_truth[truth_index] = pred_index
                return True

        return False

    for pred_index in range(len(predictions)):
        find_match(pred_index, set())

    matched_predictions = set(matched_truth.values())

    true_positives = [
        {
            "prediction": predictions[pred_index],
            "truth": ground_truth[truth_index]
        }
        for truth_index, pred_index in matched_truth.items()
    ]

    false_positives = [
        prediction
        for i, prediction in enumerate(predictions)
        if i not in matched_predictions
    ]

    false_negatives = [
        truth
        for i, truth in enumerate(ground_truth)
        if i not in matched_truth
    ]

    return {
        "tp": len(true_positives),
        "fp": len(false_positives),
        "fn": len(false_negatives),
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives
    }