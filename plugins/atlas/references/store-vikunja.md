# Wayfinder store: Vikunja

How `/atlas:wayfinder` keeps efforts in Vikunja, through Vikunja's MCP connector. The connector's registration holds the address and the account. Behaviour below was verified by hand against a live instance on 2026-12-28.

Three rules hold for every call:

- **Pass `format: "markdown"`** on every read and every write that touches a description. Without it the field is HTML.
- **Never post a comment.** The connector acts as the operator, so anything written as a comment would carry his name. Every comment on a task is therefore his. What you write goes in descriptions only.
- **A description is replaced whole, never patched.** Every `tasks_update` that carries a description sends all of it: read the task first, and send back each section you found along with your change. A section left out is erased.

## Where things are

| | In Vikunja |
|---|---|
| Effort | A project titled `<repository>: <effort>`. |
| Index | The project's first task, titled with the effort's name. Its description holds the five sections as `##` headings. A gist line under Decisions so far reads `- <waypoint title> (#<task number>): <gist>`. |
| Waypoint | Every other task in the project. Title: a short name for the question. Description: `## Question`, with context beneath it in the sections below. |
| Type | One label: `decision`, `research`, `prototype` or `errand`. |
| State | Open, or done. A done task with neither closing label is resolved. |

A task has two numbers. `id` is unique across the whole instance, and every tool call takes it. `index` is the task's number within its project, returned also as `identifier` (`#5`), and it is the number the operator sees on the task. Wherever a description points at a task by number, in a gist line or in a waypoint's own text, write the `index`. The two match only by accident. `project_tasks_list` returns both for every task, so take each from there. A task in another effort of the same repository has a number in its own project, so name that effort with it: `<title> (<effort> #<index>)`.

Labels belong to the account, not the project, and Vikunja lets two labels share a title. Attach a label by id (`task_labels_create`), with the id taken from `labels_list`. Where a title is listed twice, use the lower id. Create a label only when a `labels_list` made immediately before the create does not hold it: another session may have created it since you last looked.

A waypoint's description grows these sections, each added when it first has something to hold: `## Notes` (what the operator said, quoted and dated), `## Findings`, `## Decision`, `## Challenge`.

## Operations

- **Locate.** `projects_list`, matching the title prefix `<repository>: `. An effort is concluded when its index task is done. Its project is archived as well once nothing in it is open, and an archived project is listed only with `is_archived: true`. A concluded effort that is still listed is waiting on an errand: its open errands are the only work in it, and nothing else is on its frontier.
- **Found.** `projects_create`, then create the index task before any other so it is the project's first. Then the waypoints, in one `tasks_bulk_create` where there are several, and a label on each.
- **Read the index, the frontier, and what is unread: one call.** `project_tasks_list` with `expand: ["comment_count"]` returns every task with its `done`, labels, description and `related_tasks`. The index is the lowest-numbered task. **The frontier is computed from this list**, because filters cannot select on relations: an open waypoint is on the frontier when `related_tasks.blocked` is absent or every task in it has `done: true`. A task with `comment_count` above zero has notes the operator left.
- **Write the index.** `tasks_update` on the index task with the whole description, every section included.
- **Cut a waypoint.** `tasks_create`, then its type label.
- **Block.** `tasks_relations_create` with `task` the waypoint that waits, `other_task_id` the one it waits on, `relation_kind: "blocked"`. The inverse is created for you. Clear it with `tasks_relations_delete`. A blocker that is done no longer blocks; the relation may stay.
- **Read a waypoint, and fold in his comments.** When a task has comments, read them with `task_comments_list`. Fold each into the description under `## Notes`, as a dated quotation of what he said, then delete the comment with `task_comments_delete`. A comment still on a task means it has not been read, so fold and delete every one you read, on the waypoint in focus and on any other showing a comment count. Folding a comment decides nothing: the waypoint stays open.
- **Resolve.** `tasks_update` with the description plus `## Decision`, and `done: true`.
- **Close without resolving.** `done: true`, the label `out of scope` or `superseded`, and one line of why at the end of the description.
- **Findings and assets.** Research findings go in the waypoint's own description under `## Findings`, with their sources. An open prototype is linked with `task_references_upsert` (its URL and a title); remove the reference when the verdict is recorded.
- **Challenge.** A `## Challenge` section at the end of the affected task's description, plus the label `challenged`, so a session finds open challenges by label in the task list. Cleared, on the operator's word, by removing both.
- **Errand.** A task in the effort's project labelled `errand`, titled verb-first, its description saying what to bring back. It is the errand and the place its result lands: when the operator reports back, write what he said under `## Notes` and mark it done.
- **Conclude.** Mark the index task done. Then archive the project (`projects_update` with `is_archived: true`) unless an errand in it is still open: an archived project refuses every write, so he could not tick the errand off. In that case leave the project unarchived and say so. A later session that finds a project whose index is done and whose tasks are all done archives it.

To write to a concluded effort, on the operator's word, set `is_archived: false` first and reopen the index task.
