---
title: Your AI has no lockfile
date: 2026-12-20
tags: AI security, Agents
---
This week a CI run of mine failed on Python 3.11.1, which came out in December 2022.

I was fixing a rule in a security scanner that keeps a table of about 2,200 names you can import from the Python standard library. To be careful, I ran the tests on Linux, Windows and macOS, on Python 3.11 through 3.14, and on both the newest patch release of each and the oldest one I could install. The newest-patch jobs passed. The old ones turned up eight names that only exist in later patch releases. Two of them, `email.errors.HeaderWriteError` and `html.parser.endtagopen`, are in a current 3.11 and missing from 3.11.1. Security fixes add things in patch releases, and the docs entry for that exception has no "new in" note.

The fix was small, because Python gives you everything you need to pin it. 3.11.1 is still on python.org, with its signatures, and I expect it to be there in ten years. If I want to know exactly what my code ran against last spring, I can get the same bytes back and run it again.

Then I looked at the other dependency in a lot of the code I read now, the one called with an API key and a model name, and none of that holds.

## Every pin has an expiry date

The hosted vendors do let you pin. For most of the past year you could write `claude-opus-4-1-20250805` or `gpt-5-2025-08-07` instead of a moving alias and get that exact snapshot. Both are retired now.

I went through the vendors' deprecation tables and worked out how long the dated snapshots lived. `claude-opus-4-1-20250805` was retired on August 5, 2026, twelve months to the day after the date in its name. `claude-sonnet-4-5-20250929` got fourteen months, `gpt-5-2025-08-07` sixteen, and `gemini-2.0-flash-001` almost sixteen. The long-lived ones, like `gpt-4-0613`, made it a bit past three years. In the tables I checked, a pinned hosted model lasted between one and a bit over three years.

The notice can be short. Anthropic promises "at least 60 days' notice before retirement", and its last three notices came in at 60 or 61 days. OpenAI promises at least six months for generally available models and says previews can go with much shorter notice, "such as 2 weeks". When OpenAI shut down Codex in March 2023 it gave three days' notice, for a model about a hundred papers had used.

When a pinned Claude model is retired, "requests to it fail" with a 404, which at least sets off your alerts. Google has started doing something else. Since December 1, requests to `gemini-2.5-pro` have been routed to `gemini-3.8-flash`. The string in your config still works and a different model answers.

## Even a fresh pin only pins the weights

Anthropic's docs say this themselves:

> Model weights are fixed for a given ID, but the serving infrastructure around the model can change over time.

The same page lists what that infrastructure is: "the request router, safety classifiers, and sampling logic". It says updates to it occasionally "produce minor differences in observable behavior even when the model ID and weights have not changed." Anthropic's September 2025 postmortem covers three infrastructure bugs that changed outputs for weeks while every model ID stayed the same, and in the worst hour 16% of Sonnet 4 requests were affected by one of them. OpenAI returns a `system_fingerprint` field for the same reason, and says that when it changes "you may see different outputs".

On the current Claude API version, 2026-10-21, a request that sends `temperature` returns a 400. The migration guide covers the case where you had lowered it for more consistent output: "No other setting replaces it." The older API version still takes the parameter, but only on older models.

Anthropic gives a reason for all this. Serving cost grows roughly in line with the number of models kept live, and the company has committed to keeping the weights of every public model for as long as it exists. That's a real promise, and it covers storage. You still can't call a retired model.

## Open weights fix the expiry date

You download the file, you check its hash, and nobody can retire it. But the weights are two lines of the lockfile, and the other four are where things move.

Thinking Machines took Qwen3-235B, set temperature to 0, and asked it "Tell me about Richard Feynman" 1,000 times. They got 80 different answers. Every run matched for the first 102 tokens, and then 992 said Feynman was from "Queens, New York" and 8 said "New York City". The cause was batching. Common inference kernels give slightly different numbers depending on batch size, so each answer depended on how many other requests happened to share its batch, which depends on how busy the server is. With batch-invariant kernels all 1,000 answers matched. That costs speed: in a separate test on a smaller model, 1,000 requests took 26 seconds on default vLLM and 42 to 55 seconds in deterministic mode.

Yuan et al., in a NeurIPS 2025 paper, found that with greedy decoding at bf16, GPU count, GPU type and batch size alone moved one reasoning model's accuracy by up to 9% and its answer length by up to 9,000 tokens. vLLM, one of the common servers for these models, says it only gives reproducible output "on the same hardware and the same vLLM version", and its batch-invariant mode is an opt-in beta.

Renting open weights from someone else's API brings back most of the closed-model problem. Moonshot tested its Kimi K2 Thinking model across the hosts that serve it. Its own API had zero schema errors in 1,958 tool calls, and so did Fireworks. Together had 291 in 1,893, and Chutes had 620 in 3,657. Same model name on every one of them, and Moonshot puts the gap down to engine versions and how each host handles tool calls.

A Hugging Face repo name moves too. `revision` defaults to `"main"`, which behaves like `-latest`. Microsoft pushed new weights to `Phi-3-mini-4k-instruct` under the same name, and the model card points to a commit hash for anyone who wants the old version.

## What a model lockfile looks like

If I wanted the AI part of a system to be as boring as the Python part, I'd write down six things:

```
model:     org/name @ <full 40-char commit SHA>
weights:   sha256 of each .safetensors file
engine:    vllm==<exact version>
dtype:     bf16 (or whatever you actually serve)
hardware:  GPU model and count
kernels:   VLLM_BATCH_INVARIANT=1, or a note that you accept drift
```

The Hugging Face docs ask for the full-length commit hash, and a small tool called `hfpin`, which fails CI on unpinned downloads, appeared on PyPI three weeks ago. Safetensors matters here as well, since a hash-pinned pickle is still a pickle and loading one can run code.

Anthropic, OpenAI and Microsoft all recommend the next step in their docs: keep an eval suite and run it before any change to those six lines. On a hosted API it should also run on a schedule, because the serving side can change without a version bump.

Self-hosting a capable model costs real money, and the deterministic kernels cost throughput. What you get for it is control over when your model changes, and for plenty of products that's not worth paying for. It's still worth knowing which one you've bought. A closed model gives you a pin with an expiry date. Open weights give you a pin that never expires, and four more things to pin.

## Sources

- [OpenAI deprecations page](https://developers.openai.com/api/docs/deprecations)
- [Anthropic model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- [Google Gemini deprecations](https://aistudio.google.com/docs/deprecations)
- [Kapoor and Narayanan on OpenAI ending Codex access](https://www.normaltech.ai/p/openais-policies-hinder-reproducible)
- [Anthropic on deprecation commitments](https://www.anthropic.com/research/deprecation-commitments)
- [OpenAI advanced usage guide, on determinism](https://developers.openai.com/api/docs/guides/advanced-usage)
- [Anthropic model IDs and versions](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions)
- [Anthropic migration notes, removed sampling parameters](https://platform.claude.com/docs/en/api/migration-2026-10-21)
- [Anthropic postmortem of three recent issues](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues)
- [Thinking Machines, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [vLLM reproducibility docs](https://docs.vllm.ai/en/latest/usage/reproducibility/)
- [vLLM batch invariance docs](https://docs.vllm.ai/en/latest/features/batch_invariance/)
- [Yuan et al., Understanding and Mitigating Numerical Sources of Nondeterminism in LLM Inference](https://arxiv.org/abs/2506.09501)
- [Moonshot AI K2 Vendor Verifier](https://github.com/MoonshotAI/K2-Vendor-Verifier)
- [Phi-3-mini-4k-instruct release notes on Hugging Face](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct)
- [Hugging Face Hub download guide](https://huggingface.co/docs/huggingface_hub/guides/download)
- [hfpin on PyPI](https://pypi.org/project/hfpin/)
- [Safetensors docs](https://huggingface.co/docs/safetensors/index)
- [Hugging Face on pickle security](https://huggingface.co/docs/hub/security-pickle)
- [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
