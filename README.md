# llm-gateway

One door in front of many language models. When a model is slow, down or too expensive, the gateway deals with it, not your app. Plain Python, no other library.

It speaks the common chat format, so most apps only need a new address:

```
python -m gateway.server example.json      # http://localhost:8020/v1
python -m gateway ask example.json "What is a neutron star?"
python -m gateway report calls.db
```

`example.json` uses two free local models through Ollama. Any server with the common chat format (vLLM, LM Studio, llama.cpp) works too.

## What happens to a question

1. **Limits** (`limits.py`): is this user asking too fast, or is the money for today gone?
2. **Cache** (`cache.py`): do we already have the answer?
3. **Once** (`once.py`): if ten people ask the same at the same moment, the model hears it once.
4. **Route** (`route.py`, `split.py`): easy questions to a small model, or a new model for a few users first.
5. **Private** (`private.py`): emails, phone numbers, ID cards and keys are hidden before the question leaves, and put back into the answer.
6. **Retry** (`retry.py`): a busy model gets a second chance after a short wait.
7. **Breaker** (`breaker.py`): a broken model gets a pause, the next one takes over.
8. **Guard** (`guard.py`): an empty or broken answer counts as a failure.
9. **Log** (`log.py`, `report.py`): who, which model, how long, how much. The texts are not kept.

## Does it help?

`python examples/storm.py` sends 500 questions to pretend models that fail on purpose. The first one fails half of the time.

| | failed |
| --- | --- |
| without the gateway | 246 of 500 |
| with the gateway | 14 of 500 |

These are pretend models with failures chosen by me. It shows that the parts work together, not how your real models behave.

## Limits

- Tokens are guessed (four letters are one token) when the model does not count them.
- A stream starts only when the whole answer is there. That is the price for being able to switch models and check answers.
- The limits live in the memory of one process. Several gateways side by side do not share them.
- `private.py` finds what has a clear shape. It does not find names or addresses.
