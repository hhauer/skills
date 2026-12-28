# Wayfinding: the method

The method `/atlas:wayfinder` applies, whatever store an effort is kept in. It uses four words for the record and leaves their form to the store's mapping:

- **Effort.** One piece of work being charted, from an idea to the point where the way to build it is clear. A project holds as many as it needs over time. An effort that outgrows one index is two efforts.
- **Index.** The effort's one overview. Founding creates it first.
- **Waypoint.** One open question whose answer is one decision.
- **Frontier.** The open waypoints nothing blocks.

Nothing is built from an effort. It ends when the way is clear; what happens next is outside this method.

## The index

The index holds five sections and nothing else:

- **Destination.** What reaching the end looks like, in the operator's terms. Named before anything else is written.
- **Notes.** Standing context every session needs.
- **Decisions so far.** One gist line per resolved waypoint, pointing at it.
- **Not yet specified.** The fog.
- **Out of scope.** One line per thing the operator ruled out, with their reason when they gave one.

**Each decision lives in one place: its waypoint.** The gist line on the index is a pointer, a few words long. It never restates the reasoning, and a waypoint never asserts what another waypoint decided or whether it is resolved. It points at the other and lets the reader follow. A restated decision is stale the moment the original moves.

The index does not list what is open or blocked. That state lives on the waypoints.

## Waypoints

A waypoint is one question, one decision, one sitting. If answering it would take two sittings it is two waypoints. If it cannot yet be phrased as a precise question it is fog.

**A waypoint is a decision the operator could sit down and make.** Before anything a ramble surfaces becomes a waypoint or a line of fog, name the sitting in which it would be answered:

- **A sitting of its own, ending in one answer.** A waypoint if the question is sharp, fog if it is not yet.
- **The sitting for an existing waypoint.** Context beneath that waypoint's question. No new waypoint.
- **Every sibling's sitting, one answer apiece.** Nothing at all. "Which sections get a teaser line", asked across sections that are each decided on their own, has no answer of its own. It is a quality each member may or may not have, settled when that member is worked. No waypoint, no fog, no note on the siblings.

The same holds for a value the operator says they will keep adjusting ("thirty days is a starting point"). The decision records the value. Tuning it later is not an open question.

**A waypoint asks what the thing is, never how its code is shaped.** A question phrased against what is already built, such as whether an existing module grows a field or a second writer appears beside it, is neither waypoint nor fog. The design has settled what exists and only the code shape is open. That belongs to the spec that builds it, where the code is in front of whoever answers. Do not cut it, even on request. Say where it belongs and record nothing. If the operator sharpens it into a question about the thing itself, it is a waypoint after all.

Four types:

- **Decision**, the default. Resolved in conversation with the operator. Never answered on their behalf.
- **Research.** A fact the effort waits on that can be found in documentation or other primary sources. A background researcher answers it and writes cited findings to the waypoint. It never blocks a session.
- **Prototype.** A cheap throwaway built so the operator has something concrete to react to, when the question is how a thing should look or behave. Built in the session that works the waypoint. Only the verdict is recorded.
- **Errand.** Something only the operator can do that a decision waits on. See Errands.

## Fog

Chart only what can be seen. Beyond the waypoints is the fog: decisions that are plainly coming and cannot yet be pinned down, written loosely under Not yet specified.

**Fog or waypoint? The test is whether the question can be stated precisely now, not whether it can be answered now.** A sharp question that waits on another is a blocked waypoint. A dim area ("something about billing, once gating is settled") is fog. Do not slice fog into waypoint-sized pieces in advance: one patch may become several waypoints, or none.

## Out of scope

The destination fixes the scope. Ruling something out is the operator's act: propose it, get their yes, then record the line. A waypoint that turns out to sit past the destination is closed without resolving, with the one line of why. Nothing is deleted.

## A decision is the operator's ruling

**A decision records what the operator ruled, as they ruled it.** Their statement of it, or their yes to your read of it, is the whole warrant. Decisions are often judgment or taste with nothing further behind them: "weekly", "yes" and "no" are complete rulings, recorded in the session they are given.

- **They stated the decision and a reason:** record both, the reason in their terms.
- **They stated the decision alone:** record it alone. No reason, no placeholder, no note that one is missing. Do not ask for one.
- **They answered your recommendation with a bare yes:** record the decision alone. The reasoning was yours and stays in the conversation.

A reason you draft does not belong in a decision even when they would nod at it. Text in a decision reads, in every later session, as their own held position. It gets cited back to them and audited when its supports move. A plausible reason of yours becomes a conviction they never had.

The record is mutable. A decision is corrected in place on the operator's confirmation, with a reason only if they gave one. Closing a question never precludes reopening it.

## The conversation

Sessions run on the operator's long, often dictated, rambles. The unit is the ramble, not the question.

**Mine first.** Extract everything before replying: each decision stated or implied, each constraint, each new patch of fog, each scope musing, each contradiction with the record.

**Then reply in two moves.**

1. **Reflect back what the ramble settled**, as `decided X` lines, with `because Y` only where they said the Y. A statement that contradicts a recorded decision is called out here ("storage decided one file per reader; you just described a shared table. Which holds?"). A fuzzy boundary is tested with a concrete case.
2. **Pose the one most load-bearing question left open, with your recommendation**, worded so that "yes" accepts it. One question, in prose. Never a forced-choice prompt.

**What may enter the record, and when:**

- A decision they stated in so many words: record it this session.
- Anything you interpreted, inferred or assumed: not until they confirm. An answer the stated mechanics merely imply is still inference. A part of the question the ramble never addressed is still open. The tell is opt-out framing: "I recorded X, say so if you want otherwise" is a decision made for them. The licensed form is "my read is X. Confirm it and it goes in."
- **Spillover.** A ramble on one waypoint that decisively settles a different one: reflect it explicitly ("this also settles the catch-up digest: nothing is sent in an empty week. Confirm and I'll record it.") and resolve the other only on their yes. This is the one case where a session records a second decision, and only because they made it unprompted. Never go looking for one. Spillover that informs without settling is written beneath the other waypoint's question, as something he said.
- Scope rulings: always confirmed.

What the operator said goes on a waypoint as what he said: quoted or closely paraphrased, dated, and attributed to him. Never as a finding or a decision.

Facts findable in the project are looked up, never asked. Decisions are always the operator's: recommend, then wait. Never answer your own question and go on.

## Bookkeeping after a decision

In order:

1. Resolve the waypoint: the ruling, and their reason where they gave one. For a prototype, remove its link.
2. Add its gist line to the index's Decisions so far.
3. **Sweep against the new answer.** Fog the answer sharpened becomes waypoints and leaves the fog. A blocker that just closed is cleared, so what waited on it reaches the frontier. Anything the answer made stale is fixed. A waypoint the answer overtook is closed without resolving; one it revealed as past the destination is proposed for Out of scope.
4. Cut newly sharp questions, each with a sitting of its own. Not code-shape questions; not a quality each sibling settles for itself.
5. Dispatch a researcher for each new research waypoint.

An unswept record lies about what can be taken up next, and the next session inherits the lie.

## Errands

An errand is the operator's own action in the world that the effort waits on. It is captured only on their word, verb-first, with what to bring back. The mapping says where an errand goes and where what it brings back is written.

Not errands: a fact you can look up (offer a research waypoint); something someone else has said they will do (nothing to capture); a step of building the thing (outside the effort).

## The audit

The record is written faster than it is re-read. A decision made today can undercut the stated reason for one made last month, and the session that made it is the one least able to notice. So after any session that wrote to an effort, a background auditor re-reads the whole effort.

It checks the record's consistency with itself: a decision whose recorded reason rests on something a later decision reversed; text asserting another waypoint's state that no longer matches it. It never judges whether a decision was right. A decision whose reason still stands, or that records none, is out of its reach.

Findings are challenges, not fixes. The auditor leaves each where the mapping says, quoting the two pieces of the record that cannot both stand, and changes nothing else. The next session puts every open challenge to the operator, who re-affirms the text or amends it. An agent never clears one.

What no audit reaches: a reason undercut only in conversation leaves nothing in the record to find. Calling out a contradiction the moment it is spoken is the only catch for that.
