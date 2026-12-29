---
title: October 2026: Cloudflare's AI answered with someone else's prompt, and every check said 200 OK
date: 2026-10-31
tags: AI infrastructure, Security
---
On October 26, 2026, Cloudflare published a postmortem about an incident that had ended six weeks earlier. For about two weeks, some customers of the GLM-5.3 model on Workers AI got answers that contained pieces of other customers' recent requests. Cloudflare counted [155 affected responses](https://blog.cloudflare.com/kv-cache-exposure-remediation/). Every one was a reply to a prompt longer than 681,280 tokens.

A security researcher reported it through HackerOne, and Cloudflare says it found no evidence of deliberate exploitation. As far as anyone knows, no one needed a clever prompt. A long request fell into the gap between a config number and a bug in the serving engine, and the system answered with a healthy HTTP 200.

## A pool smaller than the window

GLM-5.3 launched on Workers AI on August 27 with a context window of 1,048,576 tokens. In Cloudflare's own words: ["we deployed GLM 5.3 with a 1,048,576-token context window, but the KV cache pool on our prefill GPUs only had room for 681,280 tokens."](https://blog.cloudflare.com/kv-cache-exposure-remediation/) That's about 65% of the advertised window.

The researcher reported strange output on September 8. Cloudflare declared an incident on September 9, reproduced the leak from two independent accounts, took the model private (requests got an HTTP 400), found the root cause the same afternoon, and put the model back up that evening, according to the [timeline mirrored on postmortem.io](https://postmortem.io/incidents/cloudflare--2026-08-27--workers-ai-glm-5-3-cross-request-kv-cache-exposure/). The affected requests looked like ordinary long-context use.

To answer a prompt, a model keeps a KV cache: the attention keys and values for every token it has already read. At this scale that cache is the main thing taking up GPU memory. Engines don't allocate it per request. They keep a big shared pool of fixed-size pages and hand pages out as needed. Freed pages aren't wiped, because wiping would cost throughput, and the next request simply overwrites whatever it uses.

Cloudflare runs SGLang in a split design. Prefill GPUs read the prompt and build the cache, then send it over RDMA to decode GPUs, which generate the reply. The prefill pool is sized at startup from whatever GPU memory is left after the weights load, and nothing ties it to the model's context length. So the first condition was a pool that couldn't hold a maximum-length prompt.

The engine did mark such requests as rejected. But per Cloudflare, the admission queues checked whether a request was finished, not whether it was rejected. The rejected request, now swapped for a one-token placeholder, went through the handoff anyway. Decode reserved pages for the full prompt. Prefill wrote one page. Decode then read all the reserved pages, and the ones nobody wrote still held earlier users' prompts and partial replies. The model read them as part of the conversation, produced a fluent answer, and the client got an HTTP 200 instead of a 400.

That's how it lasted 13 days. A garbled answer to a 700,000-token prompt looks like a garbled answer to a 700,000-token prompt.

## What the tests checked

Cloudflare says: ["we only validated HTTP response codes and engine performance at long contexts."](https://blog.cloudflare.com/kv-cache-exposure-remediation/) The long-context requests came back with successful status codes and streamed bodies, and nobody read what the bodies said.

Most of us test LLM serving like any API: status code, latency, tokens per second. For an ordinary web service that works, because a wrong body usually drags an error along with it. A model that writes fluent text from memory it may not own breaks that. "The request succeeded" and "the output is right" become separate checks, and only the first was running.

The SGLang maintainers published [their own account](https://www.lmsys.org/blog/2026-10-26-cf-security) the same day, and it goes further. They describe a second path. If a request is aborted while RDMA writes are still in flight, decode could free its slots at once, the allocator could hand them to another request, and the late writes then landed in that request's cache. "Each occurrence was silent," they write. The transfer reported success and nothing logged an error, so operators can't easily tell whether it already happened to them.

They say default prefill/decode setups were exposed from the v0.4.x line (early 2025) until v0.5.21, which "protects Mooncake and NIXL deployments by default." Their rule goes on my sticky note: ["Never free a slot an async engine may still touch."](https://www.lmsys.org/blog/2026-10-26-cf-security) The fixes include an abort that cancels both halves of a prefill/decode pair, holding freed slots until the other side confirms it has stopped, and an opt-in Adler-32 checksum on the KV transfer. A similar bug had been filed upstream as SGLang issue #30233 on July 6, seven weeks before launch.

## After the postmortem

Cloudflare moved the pool to about 2.04 million tokens, roughly twice the context window, and added a pre-deploy check that compares pool size with context length on the running engine. Before restoring the model it validated the fix with the researcher's reproduction script and its own canary-marker tests. Fixes went into SGLang v0.5.20 through v0.5.22, with a further change for NIXL and MORI in v0.5.23.

Cloudflare also described a longer project: tagging each physical KV page with its owner so that reading a page you don't own fails loudly. A prototype cost under 1% in throughput, but after a mid-August trial the team switched it off "due to reliability issues." The company says it is now starting to apply formal methods to the RDMA transfer protocol, beginning with modeling and proving parts of it.

I couldn't find any other provider publicly auditing its setup, or anyone checking vLLM and other engines for the same failure. If you run a different engine the questions still apply. Does the cache pool cover the full context length? What happens to a request that fails admission? What happens to freed pages when a transfer is aborted halfway?

155 is a small number, and it's tempting to file this under rare bug, fixed. The context window is a number in a model card and the pool size is a number in a startup script. Cloudflare says "we were aware of this mismatch before launch" and shipped anyway, because the engine was supposed to reconcile the two. My guess, and it is only a guess, is that rejection paths and very long prompts get the least testing, and they sit exactly where memory is tightest.

If I ran inference for other people, one test would go into CI before anything else. Send a prompt one token over the limit, then one exactly at the limit, and assert on the text that comes back. Plant a canary string in an earlier request and check it never shows up. That's close to how Cloudflare validated its own fix.

## Sources

- Cloudflare, [Cross-request KV cache exposure in the GLM-5.3 Workers AI model, and our remediation with SGLang](https://blog.cloudflare.com/kv-cache-exposure-remediation/)
- SGLang team, [Security update on the Cloudflare report](https://www.lmsys.org/blog/2026-10-26-cf-security)
- Timeline mirror: [postmortem.io entry](https://postmortem.io/incidents/cloudflare--2026-08-27--workers-ai-glm-5-3-cross-request-kv-cache-exposure/)
