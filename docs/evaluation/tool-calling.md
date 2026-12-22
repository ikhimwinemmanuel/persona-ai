# Tool-Calling Evaluation

## Objective

Evaluate PersonaAI's ability to correctly request the
notification tool for professional enquiries requiring
the owner's personal input.

## Methodology

- Model: Amazon Nova 2 Lite
- [Evaluation dataset](../../backend/evaluation/dataset.json): 15 labelled questions
- Positive cases (tool required): 4
- Negative cases (tool not required): 11
- Real Amazon Bedrock inference
- Tool argument validation in dry-run mode



## Results

| Metric            | Result |
|-------------------|--------|
| Decision Accuracy |  100%  |
| Precision         |  100%  |
| Recall            |  100%  |
| Validated Cases   |  15/15 |

## Confusion Matrix

|                      | Predicted Positive | Predicted Negative |
|----------------------|--------------------|--------------------|
| Actual Positive      |          4         |          0         |
| Actual Negative      |          0         |          11        |

## Key Findings

- All required notification requests were correctly triggered.
- No unnecessary notification requests were triggered.
- All four tool requests passed argument validation.
- No actual Slack notifications were sent.
- Decision accuracy was reproduced across two evaluation runs.

## Limitations

- Small evaluation dataset with limited question diversity
- Results do not establish production-wide reliability.
- Actual Slack delivery and generated answer quality
  are outside the scope of this evaluation.

## Reproducing the Evaluation

[View Tool Evaluation Script](../../backend/evaluation/evaluate_tools.py)

From the backend directory:

```bash
uv run python -m evaluation.evaluate_tools
```

## Evaluation Evidence

![Tool Evaluation Results](../screenshots/evaluation/tool-evaluation.png)
