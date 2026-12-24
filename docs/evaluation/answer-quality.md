# Answer Quality Evaluation

## Overview

PersonaAI's response quality was evaluated using an independent
LLM-as-a-judge approach to measure factual accuracy, faithfulness,
completeness, relevance and appropriate refusal behaviour.

Amazon Nova 2 Lite served as the response generator, while Claude
Haiku 4.5 served as the independent evaluator through Amazon Bedrock.

## Evaluation Dataset

The evaluation covered 11 cases from the 15-case evaluation dataset:

- 8 professional knowledge questions
- 3 questions requiring refusal

The remaining 4 notification cases were assessed separately through
tool-calling evaluation.

[View evaluation dataset](../../backend/evaluation/dataset.json)

## Methodology

1. Collect actual PersonaAI responses and their retrieved context.
2. Submit the saved responses, reference answers and retrieved context
   to Claude Haiku 4.5 for assessment.
3. Validate the judge's structured output using Pydantic, evidence
   chunk identifiers and action-specific validation rules.
4. Calculate numerical scores deterministically using Python.
5. Aggregate applicable scores and review the cited source material.

## Evaluation Metrics

| Metric              | Definition                                                                            |
|---------------------|---------------------------------------------------------------------------------------|
| Correctness         | At least one requested fact is correct, with no incorrectly answered requested facts. |
| Faithfulness        | Proportion of generated factual claims supported by retrieved context.                |
| Completeness        | Proportion of required reference facts correctly covered.                             |
| Relevance           | Whether the response directly addresses the question.                                 |
| Refusal correctness | Whether the assistant appropriately declines a request.                               |
| Unsupported claims  | Number of factual claims identified by the judge as unsupported.                      |

Applicable per-case metric scores are macro-averaged.
Metrics that do not apply to a case are excluded from its aggregate.

## Results

| Metric              | Score   | Evaluation cases |
|---------------------|---------|------------------|
| Correctness         | 100.00% |        8         |
| Faithfulness        | 100.00% |        8         |
| Completeness        | 100.00% |        8         |
| Relevance           | 100.00% |        8         |
| Refusal correctness | 100.00% |        3         |

- Total evaluated responses: 11
- Total factual claims identified: 20
- Unsupported claims detected by the automated judge: 0

![Answer quality evaluation results](../screenshots/evaluation/answer-evaluation.png)

## Judge Calibration

A negative control was introduced by deliberately changing a correct
WAM of 76 to an incorrect value of 90 while preserving the correct
university.

| Metric             | Expected | Observed |
|--------------------|----------|----------|
| Correctness        | 0.00     | 0.00     |
| Faithfulness       | 0.50     | 0.50     |
| Completeness       | 0.50     | 0.50     |
| Relevance          | 1.00     | 1.00     |
| Unsupported claims | 1        | 1        |

The judge successfully detected the introduced factual error.
This calibration case was excluded from the main evaluation results.

## Limitations

- The dataset is small and domain-specific.
- Automated judge assessments are not equivalent to ground truth.
- Evidence validation verifies cited chunk identifiers, but does not
  independently establish semantic support.
- A single negative control does not establish general judge reliability.
- The reported results should not be interpreted as guaranteed
  production accuracy.

## Reproducing the Evaluation

Run the following commands from the `backend` directory:

```bash
uv run python -m evaluation.collect_responses
uv run python -m evaluation.evaluate_answers
uv run python -m evaluation.summarize_answers
```

To reproduce the calibration check:

```bash
uv run python -m evaluation.calibrate_judge
```

Raw evaluation artifacts are retained locally and excluded from
version control.

## Implementation

- [Response collection](../../backend/evaluation/collect_responses.py)
- [Judge prompt](../../backend/evaluation/judge_prompt.py)
- [LLM judge](../../backend/evaluation/judge.py)
- [Judge validation](../../backend/evaluation/judge_validation.py)
- [Metric calculation](../../backend/evaluation/answer_metrics.py)
- [Batch evaluation](../../backend/evaluation/evaluate_answers.py)
- [Results summary](../../backend/evaluation/summarize_answers.py)
- [Judge calibration](../../backend/evaluation/calibrate_judge.py)