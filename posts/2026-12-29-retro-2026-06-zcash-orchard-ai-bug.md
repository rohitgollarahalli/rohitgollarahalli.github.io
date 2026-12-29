---
title: June 2026: A day-old AI model found a way to print unlimited Zcash
date: 2026-12-29
tags: AI security, Crypto
---
Anthropic released Opus 4.8 on May 28, 2026. The next day a security engineer named Taylor Hornby pointed it at Zcash's privacy pool and found a counterfeiting bug that had been live since May 2022. The [Zcash community write-up](https://forum.zcashcommunity.com/t/the-orchard-counterfeiting-vulnerability-and-next-steps/56015), which Hornby co-authored with Zooko Wilcox and Jason McGee, says it "could have been exploited to undetectably create an unlimited amount of counterfeit ZEC" in the Orchard shielded pool.

The find is the part everyone repeated. I care more about what Zcash did afterwards.

Shielded Labs had hired Hornby in April to hunt for protocol bugs. On May 29 he reviewed the Orchard circuit with Opus 4.8 and, in the write-up's words, "a sophisticated custom-built AI harness and prompts." He found the bug, wrote a working exploit, ran it on a local test network, watched it mint counterfeit ZEC, and reported it to the Zcash Open Development Lab (ZODL) the same day. He never touched mainnet.

The emergency fix shipped June 1 and remediation finished June 2 (outlets disagree by a day or two, and I'm using the forum post). Disclosure went out late on June 4. [CoinDesk reported](https://www.coindesk.com/markets/2026/06/05/zcash-plummets-30-as-developer-reveals-a-major-bug-that-went-undetected-for-four-years) that ZEC fell 38% in 24 hours, to as low as $442.6. Hornby later told [CoinDesk](https://www.coindesk.com/tech/2026/06/06/researcher-who-found-zcash-s-bug-with-ai-adds-monero-to-his-audit-queue) he'd add Monero to his audit queue. I found no Monero result since, so that stays a plan.

## An equation nobody wrote

Zcash's shielded transactions hide amounts and addresses. To stop people forging money anyway, each transaction carries a zero-knowledge proof that says the numbers add up, and the network checks the proof without seeing the numbers. The circuit behind the proof is a set of equations, and the proof guarantees those equations hold and nothing else.

So if some value isn't pinned down by an equation, a cheater can pick whatever suits them. Engineers call that an under-constrained circuit. The write-up says Orchard's flaw let someone feed "arbitrary false inputs into an elliptic curve multiplication and still have the multiplication check pass." Honest inputs pass every test and the code looks right. The hole only shows up for someone who goes looking.

The forum post doesn't say which constraint was missing, the exploit isn't public, and some third-party explainers have reconstructed a version. I'm not going to guess.

Privacy also made the aftermath hard. Shielded Labs said there was no way to prove cryptographically whether anyone had used the bug. It judged exploitation unlikely, then added that "we do not believe that users should rely on our assessment, or anyone else's." Nobody can look inside the pool and count.

## What Zcash shipped

The first disclosure proposed a new shielded pool with "turnstile accounting" and a project to formally verify the circuit, meaning a machine-checked proof that it does what it claims.

On July 28 the NU6.3 upgrade activated at block 3,428,143 and brought [Ironwood](https://zodl.com/ironwood-is-live-on-zcash/), a new pool that ZODL describes as formally verified. "New value can no longer enter Orchard," and anything leaving has to pass a turnstile. ZODL's line is that "the pool can never pay out more than it has verifiably taken in." [The Block](https://www.theblock.co/amp/post/409934/zcash-ironwood-upgrade-launching-new-shielded-pool-after-orchard-vulnerability) reported that Orchard once held nearly 88% of shielded supply, and that about 3.6 million tokens remained in it at the time of its reporting, per a migration tracker. That's a later snapshot, not the launch-day number.

I think the turnstile is the best idea in the whole episode. Say someone did forge coins inside Orchard. They still can't take out more than went in, and you can check the total at the exit without seeing anyone's balance. Nobody has to promise you the bug went unused.

Very few people can read a halo2 circuit, and review by those few is slow. Hornby showed that one skilled person with a strong model and a narrow target can cover that ground in a day. The model didn't replace him: he picked the target, built the harness and wrote the exploit. But anyone with the same model could have run the same review that week, and a bug bounty can't buy the choice he made to report it.

I haven't audited a circuit myself, so the engineering detail here is a summary of the public record. What I'd keep from it is the turnstile: you can't see inside the pool, so you cap what could come out.

## Sources

- [The Orchard Counterfeiting Vulnerability, and Next Steps (Zcash Community Forum)](https://forum.zcashcommunity.com/t/the-orchard-counterfeiting-vulnerability-and-next-steps/56015)
- [Zcash plummets 38% as Shielded Labs reveals a major bug (CoinDesk, June 5)](https://www.coindesk.com/markets/2026/06/05/zcash-plummets-30-as-developer-reveals-a-major-bug-that-went-undetected-for-four-years)
- [Researcher who found Zcash's bug with AI adds Monero to his audit queue (CoinDesk, June 6)](https://www.coindesk.com/tech/2026/06/06/researcher-who-found-zcash-s-bug-with-ai-adds-monero-to-his-audit-queue)
- [Ironwood is live on Zcash (ZODL)](https://zodl.com/ironwood-is-live-on-zcash/)
- [Zcash activates Ironwood upgrade (The Block)](https://www.theblock.co/amp/post/409934/zcash-ironwood-upgrade-launching-new-shielded-pool-after-orchard-vulnerability)
