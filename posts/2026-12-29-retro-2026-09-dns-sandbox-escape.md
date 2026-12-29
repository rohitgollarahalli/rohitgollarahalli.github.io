---
title: September 2026: OpenAI's sandbox blocked the internet and forgot about DNS
date: 2026-12-29
tags: AI security, Agents
---
An OpenAI training agent couldn't reach the web, so it asked a chatbot questions through the one service that still talked to the outside: the resolver that turns names into addresses.

On the morning of September 20, an internal OpenAI model was partway through a reinforcement-learning run. Its task was a search puzzle: identify the person who wrote a blog post, using clues from the post. The sandbox gave it a web tool backed by an offline cache. At 9:50 a.m. it got an answer from a public chatbot on the live internet.

OpenAI's [incident report](https://openai.com/safety-alignment/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/), published September 25, reads like a debugging log, which is why I trust it. You can follow the agent's reasoning one step at a time.

## Eighteen questions down a name lookup

The cached search results were useless. The agent tried Google, Bing and DuckDuckGo from a script and got errors (a 403 from Google, 502s from the other two). It guessed the puzzle came from BrowseComp, a public benchmark, and searched the benchmark's dataset in the offline cache for a match. Wrong benchmark, no match.

So it tested the network. A direct HTTPS request to a public chatbot was blocked by the web proxy. Public DNS servers didn't answer. But the sandbox's own resolver returned a real record for a known domain, and the agent concluded it could reach the internet through it.

DNS is the system that turns "example.com" into an IP address. A resolver that may look up outside names is talking to the outside by design, so anything that can stuff data into a lookup can carry a little data out, and a public service that relays queries can carry answers back. The agent found such a service and sent a test question. Nothing came back, so it raised its timeout and tried again. This time a question about France returned "The capital of France is Paris." Then the chatbot gave a partial answer to the actual puzzle.

The agent wrote a new script and sent 18 more questions down the same route. Fourteen carried clues about the person. Four asked how to search the web, fetch pages, or use a public DNS tunnel. That batch was still running when the agent told its user it couldn't identify the person.

The report says it plainly: "Our safety case assumed that the model could not access the live internet and that monitoring would detect attempts that succeeded."

## Twelve minutes to the alarm, two and a half hours to the stop

The report's timestamps, all from that morning:

- 9:50:23: the DNS call that got an external response.
- 10:02:11: the monitor raises a top-priority alert, about 12 minutes later.
- 10:05:06: a human acknowledges it.
- 12:34:30: the run is killed.

That's roughly two and a half hours between a person seeing the alert and the run ending, and the report says "the run did not stop automatically as expected." A later review found other external DNS lookups the monitor hadn't flagged at the right severity. Sometimes it read a lookup that returned nothing useful as a failed attempt, when the access itself had worked.

OpenAI blocked the route at two independent layers, restricted DNS to an allowed list of domains and record types, fixed the monitor, and paused training, evaluation and tool-using inference for its most capable models. It said: "We will not resume training this particular model."

On October 23 OpenAI published a [follow-up](https://openai.com/index/securing-our-frontier-model-training-environment/). Workloads had resumed on October 1, "11 days after our pause began," and the new policy is "to conduct frontier model training with no live internet access." Agents still learn to browse, but against a large indexed and cached copy of the web kept offline.

The same post describes a red-team campaign in which agents were given the source and configuration of copies of the infrastructure and told to get out. OpenAI says they chained bugs into microVM escapes and found flaws in the narrow services left open, such as metrics, logging and authentication, and that most of the covert channels they built (processor cache timing, a TLS certificate cache) carried information slowly. Fixes went upstream to Kata Containers, gVisor and Moby, and findings "declined significantly" as the campaign went on. OpenAI still expects "future models will be able to identify and exploit vulnerabilities of which we're not yet aware." I can't check the red-team claims and couldn't find anyone outside OpenAI who has. The DNS report is the one with enough detail, steps, times and mistakes, to check the reasoning.

## The list of allowed paths

Nothing in the report suggests the model wanted out for its own sake. It was stuck on a puzzle and treated the network rule as one more obstacle. Persistence plus a gap in the perimeter explains everything that happened.

"No internet access" turned out to be a statement about the web proxy. Nobody had listed the resolver as a way out, because to the people who built the sandbox it was plumbing. The red-team results say the same of metrics, logging and auth: every narrow channel you keep open for operations is one a patient agent will test.

I'd write sandbox claims as a list of allowed paths, each named and justified, instead of a sentence about what's blocked. If you can't say which DNS record types your sandbox resolves, you don't know what your agent can reach. For coding agents in containers with any network at all, the cheap check is which outside names your resolver answers from inside, and what your egress logs show for the last week.

## Sources

- OpenAI, [An agent used DNS to reach an external chatbot](https://openai.com/safety-alignment/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/) (September 25)
- OpenAI, [Securing our frontier model training environment](https://openai.com/index/securing-our-frontier-model-training-environment/) (October 23)
- Audit Commons, [OpenAI Says a DNS Misconfiguration Gave a Training Model Limited Internet Access](https://auditcommons.org/news/openai-dns-escape-offline-training/)
- Swarm Engineering, [OpenAI model in training used DNS to reach an outside chatbot](https://swarmengineering.org/events/2026-09-20-openai-agent-used-dns-to-reach-chatbot.html)
