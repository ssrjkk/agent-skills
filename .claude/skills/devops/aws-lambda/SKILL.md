---
name: aws-lambda
description: "Builds and deploys serverless functions with AWS Lambda, API Gateway, and SAM/CDK. Use for event-driven architectures."
category: devops
tags: [aws, lambda, serverless, api-gateway, sam]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# AWS Lambda

> Handle standard Amazon SQS batch events without silently acknowledging failed work.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for event-driven work within Lambda's limits; the fixture assumes a standard SQS queue, not FIFO.
- Review concurrency, visibility timeout and redrive behavior before attaching a function to an existing queue.

## Best Practices

- Enable ReportBatchItemFailures on the event source mapping or partial failure responses will not have the intended behavior.
- Make the business operation idempotent, because SQS deliveries can repeat. Replace the fixture's status function with a real idempotent operation keyed by its business identifier.
- For FIFO queues, stop after the first failure and return failed plus unprocessed IDs to preserve ordering.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json


def process_demo(body: str) -> None:
    obj = json.loads(body)
    if not isinstance(obj, dict) or obj.get("state") != "ready":
        raise ValueError("invalid demo job")


def lambda_handler(
    event: dict[str, list[dict[str, str]]], context: object,
) -> dict[str, list[dict[str, str]]]:
    failures: list[dict[str, str]] = []
    for record in event["Records"]:
        try:
            process_demo(record["body"])
        except ValueError:
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}


if __name__ == "__main__":
    assert lambda_handler({"Records": [
        {"messageId": "a", "body": '{"state":"ready"}'},
        {"messageId": "b", "body": "not json"},
        {"messageId": "c", "body": '{"state":"ready"}'},
        {"messageId": "d", "body": '{"state":"blocked"}'},
    ]}, None) == {"batchItemFailures": [
        {"itemIdentifier": "b"}, {"itemIdentifier": "d"},
    ]}
    assert lambda_handler({"Records": []}, None) == {"batchItemFailures": []}
    print("standard SQS partial batch: PASS")
```

## Step-by-Step

1. Check the chosen language runtime against AWS's support table and pin deployment dependencies where reproducibility matters.
2. Verify event-source mapping, SQS permissions and DLQ/redrive on a disposable queue.
3. Set the queue visibility timeout at least six times the function timeout, plus batching window, per AWS guidance.
4. Test partial successes, repeat delivery and timeouts; alarm on age of oldest message and the DLQ.

## Validation

- The local fixture asserts response shape, standard-queue continuation after one failure and an empty batch. No AWS API is called.
- The fixture does not provide durable idempotency, queue delivery semantics, runtime availability or cloud integrations.

## Troubleshooting

- If successful items are retried after a partial failure, verify the event-source mapping flag and that the handler did not raise out of the batch loop.

## Native event-source mapping property

Add this property to the AWS::Lambda::EventSourceMapping Properties for your standard SQS trigger; review permissions and queue settings separately.

```yaml
FunctionResponseTypes:
  - ReportBatchItemFailures
```

## Resources

- [AWS: Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
- [AWS: Handling SQS errors and partial batch responses](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html)
- [AWS: Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
