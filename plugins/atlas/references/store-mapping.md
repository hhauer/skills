# Writing a store mapping

`/atlas:wayfinder` does not know where an effort is kept. A **mapping** is one document that says how a store performs each operation the skill names. Write one per kind of store, then name it in the project's instructions:

```
Wayfinder store: <bundled name, or path to your mapping>
```

A bare name is a mapping bundled with the plugin, `references/store-<name>.md`. Anything else is a path the project keeps. Instruction files cascade, so one line high in a tree covers every project beneath it.

## What a mapping must define

| Operation | What the skill needs |
|---|---|
| Locate | Find an effort by name; list this project's efforts. |
| Found | Create an effort and its index. |
| Read the index | Destination, Notes, Decisions so far, Not yet specified, Out of scope. |
| Write the index | Change any of those sections. |
| Cut a waypoint | Create one with a question and a type (decision, research, prototype, errand). |
| Block | Record that one waypoint waits on another; clear it. |
| Read the frontier | The open waypoints nothing blocks. |
| Read a waypoint | Its question, context, findings, decision, and anything the operator left on it since the last session. |
| Resolve | Record the decision and close the waypoint. |
| Close without resolving | Ruled out of scope, or overtaken by a later decision, with one line of why. |
| Findings and assets | Where research findings are written, and how a prototype is linked from its waypoint while open. |
| Challenge | Where an audit challenge is left so the next session sees it; how it is cleared. |
| Errand | Where the operator's errand goes, and where what it brings back is written. |
| Conclude | How an effort is marked concluded, and any writes that go with it. |

## What a mapping may change

- **Where errands go.** By default an errand is a waypoint of type errand. A mapping may send the action itself to wherever the operator keeps his to-dos, leaving the waypoint as the place its result lands.
- **Writes at conclusion.** A mapping may add writes when an effort concludes.
- **The prototype tool.** By default a prototype is built with the harness's own prototyping capability.

## What a mapping may not change

How a decision is reached or recorded. A mapping adds no questions to the conversation, relaxes no rule of the method, and never has a decision written in a second place. If two mappings would make the same session say different things to the operator, one of them is wrong.

Keep the index's five section names as they are wherever the store allows, so an effort reads the same in every store.
