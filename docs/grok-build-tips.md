# Grok Build cloud-agent tips

Cloud agents do real work on a remote computer. That work spends usage. These habits keep more of the weekly pool for the jobs that matter.

Official reading:

- [Cloud Agents overview](https://docs.grok.com/build/agents-window/cloud-agent)
- [Best practices](https://docs.grok.com/build/agents-window/cloud-agent/best-practices)
- [Usage and limits](https://docs.grok.com/build/agents-window/help/models-and-usage/usage-limits)
- [Docs index](https://docs.grok.com/llms.txt)

## Scope tasks tightly

Ask for one outcome. Name the files that matter. Say how you will know it is done.

A tight task: “Fix the failing login test in `tests/test_login.py` and stop.”

A costly task: “Improve the whole app, also research competitors, and redesign the homepage.”

## Reuse agents

If an agent already cloned the repo and learned the layout, send a follow-up on **that same agent**. A new agent starts setup again.

## Avoid relaunching

If a run is still working, wait or steer it. Launching the same job a second time repeats clone, install, and exploration.

## Set up the environment once

Cloud Agent setup, saved environments, secrets, and a command that runs tests help the agent finish. An agent that cannot test its work tends to wander, and wandering spends usage.

## Put standing instructions in the repo

`AGENTS.md`, skills, and rules give the agent context it would otherwise rediscover on every run.

## Pick models with usage in mind

On current plans, first-party models draw from the included weekly pool. Third-party models in Grok Build use prepaid credit. A larger context window can increase token usage. After a heavy run, check [grok.com/dashboard](https://grok.com/dashboard).

## Archive finished agents

Plans can cap how many cloud agents run at once. Archive agents you are done with so a needed run can start.

## Check the live docs

Cloud Agent features, plan caps, and model lists change. Confirm on the official pages above before you change billing or plan.
