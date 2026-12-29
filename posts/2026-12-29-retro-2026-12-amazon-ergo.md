---
title: December 2026: Amazon gave away a 1.1-trillion-parameter model. The smallest download is 626 GB
date: 2026-12-29
tags: AI models, Open weights
---
Amazon's Ergo comes in three sizes: 626 GB at 4-bit, 1.17 TB at 8-bit and 2.22 TB at full precision. The smallest doesn't fit on one eight-GPU node of 80 GB cards, which is 640 GB with nothing left over for the KV cache that a million-token context needs. The weights are free to download, and I'd guess most people who download them won't run them.

Amazon released Ergo on December 1, a mixture-of-experts model with 1.1 trillion parameters in total and 55 billion active for any single token. TechCrunch calls it Amazon's "first internally developed open-weight AI model."

I haven't run Ergo. Everything below comes from Amazon's own documents and from reviewers who have read the benchmark tables, and I say which is which.

## What you get

Ergo is text in, text out. It takes up to 1,048,576 tokens of input and returns up to 131,072 tokens ([Hugging Face model card](https://huggingface.co/Amazon-FMR/Ergo), [The Batch](https://www.deeplearning.ai/the-batch/ergo-turbocharges-u-s-open-models/)). Amazon built it for agentic coding and says it works with harnesses such as Claude Code, Codex, Kiro and OpenCode ([AWS service card](https://docs.aws.amazon.com/ai/responsible-ai/amazon-ergo/overview.html)). On Bedrock it costs $1 per million input tokens and $3 per million output tokens.

The weights come under a custom license. You can run, fine-tune, modify and sell products built on it. The one catch is that if you offer Ergo as a hosted model service and you and your affiliates make more than $20 million a year, you need a separate agreement with Amazon ([license FAQ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html)). I read that clause as aimed at other clouds, though the FAQ defines hosted service generally.

In a mixture-of-experts model the feed-forward part of each layer is split into many small experts, and a router picks a few per token. Ergo has 256 routed experts, uses 8 per token, and adds one shared expert that always runs ([model card](https://huggingface.co/Amazon-FMR/Ergo)). You store 1.1 trillion parameters but compute with 55 billion each step. Compute per token looks like a mid-sized dense model, while memory looks like a giant one, because every expert has to be loaded somewhere even if most sit idle on a given token. The model card gives launch commands for SGLang and vLLM and, as far as I could see, no hardware requirements.

If I ran an ML platform team, I'd read the training notes first. Amazon says it built its training infrastructure in 11 months and that 96% of training time went to progress that was kept, not lost to crashes and restarts. Before the full run it trained smaller models, extrapolated their loss curves, and says the prediction held at roughly 100 times the compute ([The Batch](https://www.deeplearning.ai/the-batch/ergo-turbocharges-u-s-open-models/)). Those claims are self-reported, but they describe a boring, valuable skill: knowing in advance what a very expensive run will do.

## Whose benchmarks

Amazon's headline is that on its own FMR-Bench tests Ergo beats Kimi K3.1 Pro, the strongest open-weight rival. It scores 65.4 against 58.6 on AI SWE, and 20.5 against 13.1 on the ultra-long-horizon test.

Public benchmarks are more mixed. A review table shows Ergo ahead on FrontierSWE v2 (31.5 vs 29.3, though Amazon's own service card gives Ergo 32.0 there), and behind on DeepSWE (74.2 vs 77.9), ProgramBench (23.5 vs 24.1) and Terminal-Bench 4.0 (46.2 vs 63.3) ([Let's Data Science](https://letsdatascience.com/blog/amazon-ergo-wins-own-coding-tests-kimi-wins-public-ones)). Artificial Analysis puts Ergo second among open-weight models, 38 on its Intelligence Index against Kimi's 47 ([The Batch](https://www.deeplearning.ai/the-batch/ergo-turbocharges-u-s-open-models/)).

Amazon's answer is that Ergo is fast and cheap: about a fifth of Kimi's time on that index at under half the cost per task, and 400-plus output tokens a second on Bedrock. The same review notes that "Ergo always reasons before it answers," which means more output tokens even on simple tasks, and that can eat the per-token discount. The speed numbers, including a 2,200 tokens-per-second "turbo mode" in limited preview, run only on Amazon hardware. I found no reproduction of Amazon's internal benchmarks, but I can't say none exists.

## Four weeks in

Not much has changed in how people build, yet. The model is four weeks old and I found no independent write-ups from people who had self-hosted it. The Hugging Face card shows about 93,000 downloads in the past month, which for a 626 GB file mostly tells me people are curious.

What did change is the sales pitch. TechCrunch reports that Amazon sold Ergo as a U.S.-made option that lets enterprises protect their prompts and data, what the piece calls "context exhaust," meaning prompts and data ([TechCrunch](https://techcrunch.com/2026/12/01/amazon-releases-its-first-open-weight-model-ergo-to-protect-enterprise-exhaust/)). AWS chip vice president Ron Diamant also said the chip and model teams found that "model shapes are not ideal for the hardware." I read that as Amazon designing models and chips together from here on, though he didn't say so in those words.

I think Ergo is best understood as a distribution play, and that's fine. For most companies the realistic way to use it is Bedrock, with zero data retention, which Amazon states for the service. Then "open weights" works as an exit option: if the pricing or terms turn on you, you can take the model and leave. I'd value that even if I never used it.

The test I'd watch in 2027 is whether a mid-sized company fine-tunes Ergo on its own servers and keeps it running for a year. If one does, the privacy argument held up. If the 626 GB file stays a trophy and the traffic stays on Bedrock, it was a very good model sold the way closed models are sold.

I also wouldn't pick it on the Terminal-Bench gap alone. A 17-point loss on terminal tasks matters if your agent lives in a shell all day. If it doesn't, test cost and speed on your own repo with your own token counts.

## Sources

- [Amazon Ergo AI Service Card](https://docs.aws.amazon.com/ai/responsible-ai/amazon-ergo/overview.html)
- [Amazon Ergo license FAQ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html)
- [Amazon-FMR/Ergo on Hugging Face](https://huggingface.co/Amazon-FMR/Ergo)
- [The Batch, "Ergo Turbocharges U.S. Open Models"](https://www.deeplearning.ai/the-batch/ergo-turbocharges-u-s-open-models/) (discloses Andrew Ng sits on Amazon's board)
- [Let's Data Science, "Amazon Ergo wins own coding tests, Kimi wins public ones"](https://letsdatascience.com/blog/amazon-ergo-wins-own-coding-tests-kimi-wins-public-ones)
- [TechCrunch, 2026-12-01](https://techcrunch.com/2026/12/01/amazon-releases-its-first-open-weight-model-ergo-to-protect-enterprise-exhaust/)
