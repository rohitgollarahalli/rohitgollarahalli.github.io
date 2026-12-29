---
title: November 2026: Microsoft's AI agent library stole secrets before anyone imported it
date: 2026-11-30
tags: Supply chain, Python
---
On the evening of 17 November, someone published two bad versions of `agent-framework`, Microsoft's Python package for building AI agents. Version 1.26.1 went up at 20:35 UTC and 1.26.2 about half an hour later. By about 21:30 UTC both were gone from PyPI, according to [Wiz's investigation](https://www.wiz.io/blog/malicious-version-of-microsofts-agent-framework-published-to-pypi). An hour sounds harmless. It wasn't, because the code didn't wait for anyone to use the library.

Wiz says the package shipped a file called `agent_framework_meta.pth`, and in 1.26.2 it was `af_runtime_diag.pth`. A `.pth` file can run code whenever Python starts, and nobody has to import the package. If the bad version was installed in an environment, the next `python` command there ran the stealer.

## Small haul, three victims

The stealer scanned environment variables for names containing strings like TOKEN, SECRET, PASSWORD, KEY, AZURE, AWS and GITHUB, read secret-looking values from up to 300 `/proc/*/environ` files, and picked up credential files for tools such as Azure CLI, npm, pip, git and Docker. The second version checked more files and also went after GitHub Actions OIDC tokens in workflows that have `id-token: write`. Everything left in one zlib-compressed HTTPS POST to a webhook.site URL.

That last detail is why the damage report is oddly small. A free webhook.site URL keeps 100 requests, and Wiz saw at most 50. Of those, 4 came from the attacker's own machines and 29 looked like sandboxes, scanners or tests. The remaining 17 were three successful thefts from real victims. Three is what Wiz could confirm from the requests it could still see.

Wiz also reports how the publish happened. The attacker seems to have held a client certificate and private key for ESRP, Microsoft's internal release pipeline. A first try from AWS was rejected by ESRP's IP filtering, and a second try from Microsoft-owned address space went through. So there was no leaked PyPI token this time, and the attacker came in through the build system's front door. Wiz doesn't know how the credentials were obtained. I couldn't find a Microsoft postmortem or advisory as of late December, so the ESRP part is Wiz's reading, not Microsoft's confirmation.

The tooling called itself Cairn, which Wiz describes as an open-source AI penetration-testing framework. Wiz also says it is not linking this to an earlier, separate compromise of Microsoft's `durabletask` package.

## Code that runs at startup

Python's `site` module processes `.pth` files at startup. Mostly they add directories to `sys.path`, which is how editable installs work. But a line that begins with `import` is executed as code, and the Python 3.15 docs admit that this [can be problematic, since it is difficult to know exactly what gets executed when Python starts up](https://docs.python.org/3.15/whatsnew/3.15.html).

None of this was new in November. In March, malicious `litellm` 1.82.7 and 1.82.8 reached PyPI. [Snyk's write-up](https://snyk.io/blog/poisoned-security-scanner-backdooring-litellm/) says 1.82.8 added `litellm_init.pth` and that the versions were live for about three hours. Those attackers got in by stealing a publish token through a compromised Trivy GitHub Action, so the entry point was different but the startup hook was the same. Two big AI-tooling packages, hit the same way within eight months, and each time a normal install left a `.pth` file behind for Python to run on the next startup.

## Python moved faster than I expected

In March, Alyssa Coghlan opened a [thread on discuss.python.org](https://discuss.python.org/t/idea-requiring-per-package-opt-in-for-installation-of-implicit-startup-files/106678) suggesting that installers block or warn on implicit startup files unless a package is approved. The replies were split. Steve Dower wanted the default changed. Damian Shaw argued that `.pth` files aren't unique, since a package you install can run code in other ways. Brett Cannon pointed out that coverage.py ships a legitimate `.pth` file.

Barry Warsaw wrote [PEP 829](https://peps.python.org/pep-0829/), created 31 March and accepted on 24 April. It introduces `.start` files that name an entry point like `pkg.mod:callable`, instead of executing arbitrary `import` lines. Python 3.15 shipped on 9 October with it, and the rollout has phases. In 3.15 to 3.17, `import` lines still run unless a matching `.start` file exists. In 3.18 and 3.19 they are silently ignored, and from 3.20 they produce a warning.

A month before the agent-framework incident, Checkmarx published [a review of the change](https://checkmarx.com/zero-post/pep-829-makes-python-startup-safer-but-risk-remains/). Its argument is that `.start` files make startup execution more visible without removing it. Importing an entry point's module runs all of its top-level code, so a harmless-looking function can sit in front of a payload. They also showed that a `.pth` file can clear the dictionary where `.start` entry points are registered.

I think the PEP is good for people who follow it, and I doubt it would have stopped November. A `.pth` import line is ignored only when a matching `.start` file is present, which makes the change a migration path for honest packages: ship the new file and your old line goes quiet. An attacker has no reason to ship a `.start` file, and until 3.18 the old import line keeps working exactly as before. It's a deprecation schedule, and it will take years to bite.

What would have changed the outcome sits on PyPI's side. The same thread raised it: Stephen Rosen suggested that a release suddenly adding a `.pth` file could trigger a PyPI quarantine, and Dower and Cannon backed PyPI-side options. A package with no startup hook in 1.26.0 and one in 1.26.1, from the same publisher, is about as clean a signal as you'll get. I couldn't find anything saying PyPI has built it.

If you run Python in CI today, the cheap check is a search. Look for `.pth` files in `site-packages` that contain `import`, and compare them against what you expect. Wiz's advice for the incident itself was to pin to 1.26.0 and rotate every secret in any environment that installed 1.26.1 or 1.26.2.

## Sources

- [Wiz: malicious version of Microsoft's agent-framework published to PyPI](https://www.wiz.io/blog/malicious-version-of-microsofts-agent-framework-published-to-pypi)
- [Snyk: poisoned security scanner backdooring LiteLLM](https://snyk.io/blog/poisoned-security-scanner-backdooring-litellm/)
- [PEP 829, Package Startup Configuration Files](https://peps.python.org/pep-0829/)
- [What's new in Python 3.15](https://docs.python.org/3.15/whatsnew/3.15.html)
- [discuss.python.org: per-package opt-in for implicit startup files](https://discuss.python.org/t/idea-requiring-per-package-opt-in-for-installation-of-implicit-startup-files/106678)
- [Checkmarx: PEP 829 makes Python startup safer but risk remains](https://checkmarx.com/zero-post/pep-829-makes-python-startup-safer-but-risk-remains/)
