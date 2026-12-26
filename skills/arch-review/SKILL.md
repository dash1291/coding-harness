---
name: arch-review
description: "Draft a design or architecture review document as one self-contained HTML file and open it in Crit for inline review. Use only when the user explicitly invokes /arch-review or directly asks for a review document; a generic request to review code or explain a design does not count."
argument-hint: "[topic, or path of an existing review document to revise]"
---

# Design review document

## Purpose

A document the user decides from in Crit, in rounds. They read the summary and the decisions; everything else exists to let them answer. A document ordered as a work report (what was built, what was tested, decisions at the bottom) buries the point; do not write it that way.

Invoking this skill is a direct request to use Crit, so the Crit skill's condition is met.

## Step 1: Gather before writing

1. **Find the direction the user already gave.** Before writing any decision, search memory, earlier plans and the user's past messages for what they already said on it. Quote it with its date. Where they gave a direction and nothing departs from it, it is settled and is not asked again. Where a spec or the build departs from it, the decision says so and asks whether their direction stands. A design rule is one kind of prior decision; quote it when it exists.
2. **Collect the facts**, each with its source: file and line, document, command and its result, date. Test results, comparisons, measurements, the state of branches and deployments.
3. **Check every claim** against code, a diff, a log or a result. Note where each check ran. What you could not check goes under "Not checked", never into the body as fact.
4. **Name the source document** the work follows, if there is one: a spec, design note or plan that later work is built from. Its path goes in the meta line; with none, the meta line says "Source document: none".

## Step 2: The frame

Start from `template.html` in this skill's folder. It has the styling, light and dark, and the frame. Four parts are fixed, in this order; the body is free.

1. **Summary.** At most five bullets. The last gives the count of OPEN and CLOSED decisions and whether any answer opens more.
2. **Body.** Headings chosen for the topic; the nav gets one anchor per body section. Rules:
   - Every fact names its source (file:line, document, command, date).
   - Anything proposed or not built is labelled so; in a diagram it is dashed in the accent colour.
   - No section exists to satisfy a template. A section with nothing to say is left out, and this holds for the sub-tables of Sources and state too.

   Example bodies, to copy from and not to fill in whole (the template comment holds blocks for a diagram, who owns what, options, request flows, build against target, and decided in this review; a decision note or migration body is written freehand):

   | Document | Body sections |
   |---|---|
   | Build audit | Request flows (before, built now, target); build against target with a status per piece; what is missing; choices that were mine |
   | Design proposal | Where each piece moves; who owns what; options with their outcomes |
   | Decision note | Background per decision only |
   | Migration | Steps; rollback; what changes for clients |

3. **Decisions table.** See "Decisions in rounds" below. Numbers continue from the source document's last decision when there is one, and start at D1 when there is none.
4. **Sources and state.** What was read at which commit or date, what runs where, and what was not checked. Risks and limits go here or in the body, as the author chooses.

## Decisions in rounds

The decisions form a tree: an answer settles one decision and opens the ones that hang off it. Keep the tree yourself. The document shows only what can be answered now and what has been answered. Each Finish Review in Crit is one round.

- **Design questions only.** A row asks about the design: what the feature does, where a piece belongs, what a user gets. Housekeeping does not go in the table: who runs a check, when to push, which pull request merges first, rewording a criterion, whether to add a document. Decide those yourself and list them in the body as choices that were yours, or raise the few that need the user's say (a push, a deploy) in chat when the time comes.
- **One table, with a Status column.** The table holds every question the review has asked. The first column is the status, OPEN or CLOSED. OPEN rows come first; CLOSED rows follow in id order. A line under the table gives the counts ("3 OPEN, 12 CLOSED"). There is no separate list of answered decisions.
- **OPEN rows.** Only the decisions whose prerequisites are settled. A decision that depends on an open one is not shown, not even as a title: its question and options change with the parent's answer, so it is written after that answer. Each OPEN row has a plain question that can be read alone, worded so that "yes" accepts your recommendation; the background needed to answer it; what follows from yes and from no; and why you recommend yes. Where you have no basis to recommend, ask an open question and say what the answer depends on. A decision that blocks building comes first and carries a "blocks building" label.
- **CLOSED rows.** One line: the question, the answer in a few words, its date, and a link to where it is recorded in the document. The decision itself is stated there, not in the table. A question an earlier answer opened says "Opened by D4". A question that was withdrawn is CLOSED too, and says what replaced it.
- **When a row flips.** OPEN becomes CLOSED when the answer is recorded in the document and in the source document, in the round the user gave it. A row the user only asked something on stays OPEN: answer in the thread, add what they needed to the background, and wait for the decision. A later comment that reopens a settled choice turns its row OPEN again, with the date.
- **Closed rows start empty.** In the first round nothing is CLOSED, so the document has no CLOSED rows and no record of answers yet; add them as answers arrive.
- **Stable ids.** Each decision gets a number (D1, D2, ...) and keeps it for the life of the review. Numbers are not reused.
- **What is still to come.** The line under the table names the OPEN rows whose answers open further questions, without writing those questions out. If none do, it says so.
- **Facts are yours to find.** Do not ask the user for anything you can look up in code, memory or their earlier messages. Only decisions go to them.
- **Done** when no row is OPEN and the last answers opened no further question.

## Writing rules

- **State each fact once.** Other sections link to it. A fact repeated in six places gets updated in five.
- **Label what is not built.** Target flows, proposed steps and recommendations must read as proposals.
- **Own your choices.** List the choices that were yours separately from what the user asked for, and say plainly where one conflicts with a direction they gave. Do not justify a choice with an earlier phrase of theirs that did not cover it.
- **A passing check proves what it checked.** If results show two paths behave the same, say that they do not show the code is in the right place.
- **Spell out every code.** The first time D1, S4a or a ticket number appears in a document, put it in words beside the code. A reader a week later does not remember the codes.
- **Keep everything needed to decide.** When revising an existing document, carry all of its content over; reorder and merge, do not drop.
- **Plain and short.** No emojis. Numbers with their unit and what they count. Detail belongs in Sources and state.

## The diagram

- Inline SVG in the page, styled by the template's classes so it follows light and dark mode.
- One box per component, with a short sub-label of what it owns.
- Number the arrows and explain each number in an ordered list under the diagram. Do not put sentences on arrows.
- Solid arrows are built. Dashed arrows in the accent colour are target only, and their list entry starts with "Target, not built:".
- Route arrows so they do not cross: stack components in a column and run the long calls along the outside.

## Step 3: Render and look (optional)

Where a headless browser exists (on Linux, `google-chrome` or `chromium` with the same flags), render the page once and read the image before showing the document:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --window-size=1100,1500 --screenshot=/tmp/design-review.png "file://<absolute path of the document>"
```

This captures the top 1,500 pixels; raise the height to see further down. Check that the diagram's arrows and numbers are where you meant them, that links are readable, and that no table overflows. A box without a browser skips this step and relies on the Crit preview.

## Step 4: Review in Crit

Save the document in the repository's docs or reports folder, or in the scratchpad when it belongs to no repository, named with the date. Do not commit it unless asked.

Open it with `crit preview <file>`, not bare `crit`: bare `crit` on an `.html` file shows the page source, and `crit preview` shows the rendered page. Follow the `crit` skill's loop and the `crit-watch` skill: wait for the review, answer each comment in Crit, edit the document where a comment asks for it.

- A question in a comment is discussion. Answer it; do not build on it.
- When the user answers a decision, record it with its date in the body and in the decisions table (row turns CLOSED), and write it into the source document in the same round: change the rule, scope or behaviour it affects, and mark the question answered with its date. Say in the reply which sections of the source changed. If an answer conflicts with the source, update the source; the review records the decision, the source carries it forward.
- Then write the next round from the answers: the decisions they unblocked, and any new question an answer raised. Look up the facts those questions need before writing them.
- A row the user did not answer stays OPEN and unchanged. They answer some now and others later.
- A finished review with no comments approves the document only. It is not a go to change code, commit or deploy. Propose the first build step and wait.
