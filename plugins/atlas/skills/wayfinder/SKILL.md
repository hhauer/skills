---
name: wayfinder
description: Use when work is too big or too unclear for one spec-and-build cycle and its open decisions need charting and settling one at a time with the operator — founding an effort with a destination, charting open questions as waypoints and fog, resolving a waypoint, sweeping landed research, capturing an errand, or concluding an effort. Also when the operator names an existing effort, map, waypoint or frontier. Works over whichever store the project names in a "Wayfinder store:" line.
---

# Wayfinder

Chart the decisions between an idea and the point where the way to build it is clear, then settle them with the operator one at a time. The record is an **effort**: an index, and one waypoint per open decision. Nothing is built from it.

Two documents come before anything else:

1. **The method.** Read `${CLAUDE_PLUGIN_ROOT}/references/wayfinding.md`. It defines waypoints and fog, the four waypoint types, how the operator's rambles are read, what may enter the record and when, and the bookkeeping after a decision. This file is the flow around it.
2. **The store mapping.** The method names operations (found an effort, cut a waypoint, resolve it); a mapping says how the project's store performs each one. Find it as below and read it in full before reading or writing the effort.

## Find the store

Look in the project's instructions for a line of the form `Wayfinder store: <value>`.

- A bare name, such as `Wayfinder store: tracker`, is a mapping bundled with this plugin: `${CLAUDE_PLUGIN_ROOT}/references/store-<name>.md`.
- Anything with a slash or a file extension is a path to a mapping document the project keeps.

**With no such line, stop.** Tell the operator the project names no wayfinder store and ask which to use. Do not pick one, do not look for a likely candidate, and write nothing until they answer.

Everything below is done through the mapping. Where this file or the method says "the index" or "resolve the waypoint", the mapping says what that is in this store. A mapping decides where things are kept. It never changes what you ask the operator or what you record.

## Choose the session

Read the effort's index and its frontier. Read a waypoint in full only when it is the one being worked. Then the session is one of four kinds, chosen from what the operator brought:

- **Founding**, when they bring something with no effort yet.
- **Charting**, when they open up an area of an existing effort without asking to settle anything.
- **Resolving**, when they name a waypoint or ask what to look at.
- **Concluding**, when no open waypoint and no fog remain.

**A session records one decision.** Founding and charting record none. A resolving session settles its one waypoint, does the bookkeeping that follows, and ends there. Research waypoints are the exception: any number may be cut, dispatched or swept in a session. When the operator offers a second, unrelated decision in the same breath, record the first, write what they said about the second beneath that waypoint's question as something he said, and tell them it gets a session of its own. Do not record it and do not argue the point; a new session is cheap.

## Every session starts by reading what landed

Before new work on an existing effort:

- **The operator's notes.** Whatever the mapping says the operator may have left on a waypoint since the last session is read and handled as the mapping directs. This applies to the waypoint in focus and to any other the mapping lets you see has unread notes.
- **Landed research.** A research waypoint whose findings have arrived is resolved: one gist line on the index, and the bookkeeping in the method.
- **Open challenges.** Any challenge the audit left is put to the operator this session. They re-affirm the challenged text or amend it. A challenge is never cleared without them, and never edited by you.

## Founding

1. **Offer first.** A map is built on the operator's word. If they are circling something map-shaped and have not asked, say so and ask.
2. **Name the destination in conversation, before anything is written.** What reaching the end looks like, in their terms. Reflect it back and get their yes.
3. **Fan out.** Read the project first: code, specs, documents. Surface the open decisions shallowly, without going deep on any one. **If no fog turns up**, the way is already visible and the whole job fits one session, say so and found nothing. Ask whether to plan and build it directly instead.
4. **Write it.** Found the effort and its index, then cut one waypoint for each question sharp enough to state precisely now. Everything dimmer goes on the index as fog, in loose prose. Wire up what blocks what. Out of scope holds only what the operator has ruled out.
5. Dispatch a researcher for each research waypoint (see Background agents), then the auditor.

Charting an area of an existing effort is steps 3 to 5 over that area, after naming what done looks like for it.

### Charting resolves nothing

Every question the fan-out surfaces stays open, including the ones you could answer now.

| Pull | What to do |
|---|---|
| "This one is obvious, I'll record the answer" | Chart it. An obvious answer is cheap to confirm in its own session and a wrong one poisons the record. |
| "They implied the answer while describing the idea" | An aside is not a worked decision, however settled it sounds ("that's a given"). Write what they said beneath that waypoint's question, as something he said, and leave the waypoint open. |
| "The what is settled; the open question is how the code takes it" | That question belongs to the spec that builds the thing. Do not cut it, even when asked to put it on the frontier. Say so, record nothing, and let them sharpen it into a question about the thing itself if it is one. |
| "I'll sketch the likely design in the fog" | Fog holds questions that cannot be sharpened yet, never answers. |

## Resolving

1. **Fix the focus.** The operator usually names it. If they do not, recommend the frontier waypoint whose answer unblocks or reshapes the most, say why, and ask. If the frontier is empty and fog remains, ask how to turn the fog into waypoints.
2. **Work it** by the method's conversation discipline: mine the ramble, reflect back what it settled, call out contradictions with the record, pose the one most load-bearing open question with a recommendation.
3. **Record the decision as ruled.** Their reason when they gave one, in their terms. The ruling alone when they did not: no reason asked for, none supplied.
4. **Bookkeep** as the method lists: resolve the waypoint, add its gist line to the index, sweep fog and blockers against the answer, cut what newly sharpened.
5. Dispatch researchers for new research waypoints, then the auditor. Tell the operator what is now on the frontier and stop.

A **prototype** waypoint is worked in the session: build the throwaway with the harness's own prototyping tool (or whatever the mapping names), link it from the waypoint as the mapping says, and let the operator react. Their verdict is the decision. Recording it removes the link; the prototype is disposable.

### The pull to build

A resolved waypoint will sometimes look like ten minutes of code, and the operator may say "just do it while we're here". That pull marks the edge of the map. Record the decision, leave the code alone, and say where the build belongs: its own change, started outside this session. That holds for a one-line change too.

## Errands

An errand is something only the operator can do that the effort waits on: a call, a purchase, a question to a person. Capture one only on their word. When a ramble mentions such a thing, ask; when they say yes, capture it as the mapping directs, worded verb-first with what to bring back.

- A fact you could look up is not an errand. Offer a research waypoint.
- Something another person has already said they will do is not an errand. Nothing is captured; a waypoint that waits on it simply stays open.

## Concluding

When an effort has no open waypoint and no fog, propose concluding it.

1. Report the decisions, by their gist lines.
2. List the discrete actions the decisions leave that are the operator's own to do, and ask whether they want any captured as errands. "None" is a complete answer. Ask before concluding, so an errand they want can still be written.
3. On their answer, capture exactly the ones they named, then conclude the effort as the mapping directs, including any extra writes it lists. A mapping adds writes here, never questions.

## Background agents

Dispatch each as a plain, unnamed background agent. Neither blocks the session.

- **`atlas:waypoint-researcher`**, one per new research waypoint, the moment it exists. Hand it the waypoint, the effort, and the mapping (the same name or path the store line gave).
- **`atlas:wayfinding-auditor`**, once, at the end of any session that wrote to an effort, founding included. Hand it the effort, the mapping, and the waypoints the session touched.
