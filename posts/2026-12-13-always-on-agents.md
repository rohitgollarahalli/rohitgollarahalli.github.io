---
title: Anthropic's guide to always-on agents
date: 2026-12-13
tags: Agents, AI security
source: https://x.com/sedZeplinn/status/2131931527944478789
---
Anthropic published a guide to building always-on agents. Short version: the agent is never really "on". It runs in short bursts with long gaps, and everything it needs between bursts lives outside the model. It names five pieces:

- Inbox. Webhooks, schedules and background jobs all write to one durable list, so a crash can't lose an event. Events are deduplicated by the ID the source gives them, and only one worker works an inbox at a time.
- Timers. A follow-up ("check if they replied") or a schedule ("every morning"). They sit in their own store. A timer never starts a run itself: a scheduler finds the due ones and drops an event in the inbox.
- Memory. Files on durable storage, not in the context window. Store only what can't be looked up again, otherwise keep a pointer. A small index loads every run, the rest on demand.
- Permissions. Every tool call is allowed, blocked or sent to a person. The guide says this is where the risk is, because a run holds the user's access and nobody is watching it.
- Outbox. The user gets the result, not a live stream. Its advice: start quiet and earn attention.

The part I'd copy first is the credential proxy: a service outside the agent adds the keys to each outgoing request, so the agent never holds one. If it gets tricked, there is no key to leak.

The gap, in my view: the inbox accepts events from webhooks, and the agent writes its own memory. So text a stranger puts in a webhook can end up in memory and be read back in every later run. The guide mentions prompt-injection checks once, as something to do during the run. For an agent that runs unattended for months, I'd treat that as the main design problem, not a footnote.

Source: https://claude.com/resources/articles/building-always-on-agents
