---
name: arch-review
description: "Draft an architecture review document as one self-contained HTML file and open it in Crit for inline review. Use only when the user explicitly invokes /arch-review or directly asks for an architecture review document; a generic request to review code or explain a design does not count."
argument-hint: "[topic, or path of an existing review document to revise]"
---

# Architecture review document

Write a document an architect can decide from, then review it with the user in Crit.

The reader decides on a design. They read top-down and may stop after the decisions. So the design and what needs deciding come first, and the evidence comes last. A document ordered as a work report (what was built, what was tested, gaps, decisions at the bottom) buries the point; do not write it that way.

Invoking this skill is a direct request to use Crit, so the Crit skill's condition is met.

## Step 1: Gather before writing

1. **Find the design rule.** The rule is the user's, not yours: the sentence that says what belongs where. Quote it with its date. If the user has not stated one, ask for it before writing; a review without a rule has nothing to measure the build against.
2. **List every piece** the rule sorts: each responsibility, route, hook or module, where it lives now, and where the rule puts it. Pieces you cannot sort become open decisions. Do not sort them yourself and present the result as settled.
3. **Collect the evidence**: test and check results, comparisons, measurements, line counts, the state of branches and deployments.
4. **Check every claim** against code, a diff, a log or a result. Note where each check ran. What you could not check goes under "Not tested", never into the body as fact.
5. **Name the source document** the build follows, if there is one: a spec, design note or plan that later work is built from. Its path goes in the review's meta line.
6. **Find the direction the user already gave.** Before writing any decision, search memory, earlier plans and the user's past messages for what they already said on it. Quote it with its date. Where they gave a direction and nothing departs from it, it is settled and is not asked again. Where a spec or the build departs from it, the decision says so and asks whether their direction stands.

## Step 2: Write the sections in this order

Start from `template.html` in this skill's folder. It has the styling, light and dark, and an example of each section.

1. **Summary.** At most five bullets: the rule, what is built and proven, what deviates from the rule, what needs deciding (how many questions are OPEN and how many CLOSED, and whether more follow), the state (committed or not, what is running).
2. **Design.** The rule with its date. One diagram of the components and the calls between them. One table of who owns what in the target. If a design choice had alternatives that were tried, one table of the options and their outcome.
3. **Request flows.** One table, one row per kind of request, with columns for before, built now, and target. Say where a target flow is not designed yet.
4. **Build against target.** One row per piece from step 1: where it is, where the rule puts it, and a status (in place, wrong side, not moved, open decision, not tested). Follow it with what is missing or different, and with the choices that were yours.
5. **Decisions needed.** One table of every question in the review, each OPEN or CLOSED. See "Decisions in rounds" below.
6. **Next steps.** A numbered order. State that none is started and which steps depend on which decisions.
7. **Risks and limits.** Operational limits, behaviour changes for clients, and everything not tested.
8. **Evidence.** State of repositories and deployments, check results, comparisons, measurements, code changes with line counts.

When there is no existing build (a design proposed before any code), drop section 4 and the "before" and "built now" columns of section 3.

## Decisions in rounds

The decisions form a tree: an answer settles one decision and opens the ones that hang off it. Keep the tree yourself. The document shows only what can be answered now and what has been answered. Each Finish Review in Crit is one round.

- **Design questions only.** A row asks about the design: what the feature does, where a piece belongs, what a user gets. Housekeeping does not go in the table: who runs a check, when to push, which pull request merges first, rewording a criterion, whether to add a document. Decide those yourself and list them under "Choices that were mine", or raise the few that need the user's say (a push, a deploy) in chat when the time comes.
- **One table, with a Status column.** The table holds every question the review has asked. The first column is the status, OPEN or CLOSED. OPEN rows come first; CLOSED rows follow in id order. A line under the table gives the counts ("3 OPEN, 12 CLOSED"). There is no separate list of answered decisions.
- **OPEN rows.** Only the decisions whose prerequisites are settled. A decision that depends on an open one is not shown, not even as a title: its question and options change with the parent's answer, so it is written after that answer. Each OPEN row has a plain question that can be read alone, worded so that "yes" accepts your recommendation; the background needed to answer it; what follows from yes and from no; and why you recommend yes. Where you have no basis to recommend, ask an open question and say what the answer depends on. A decision that blocks building comes first and carries a "blocks building" label.
- **CLOSED rows.** One line: the question, the answer in a few words, its date, and a link to where it is recorded in the Design section. The decision itself is stated in Design, not here. A question an earlier answer opened says "Opened by D4". A question that was withdrawn is CLOSED too, and says what replaced it.
- **When a row flips.** OPEN becomes CLOSED when the answer is recorded in Design and in the source document, in the round the user gave it. A row the user only asked something on stays OPEN: answer in the thread, add what they needed to the background, and wait for the decision. A later comment that reopens a settled choice turns its row OPEN again, with the date.
- **Stable ids.** Each decision gets a number (D1, D2, ...) and keeps it for the life of the review. Numbers are not reused.
- **What is still to come.** The line under the table names the OPEN rows whose answers open further questions, without writing those questions out. If none do, it says so.
- **Facts are yours to find.** Do not ask the user for anything you can look up in code, memory or their earlier messages. Only decisions go to them.
- **Done** when no row is OPEN and the last answers opened no further question.

## Writing rules

- **State each fact once.** Other sections link to it. A fact repeated in six places gets updated in five.
- **Label what is not built.** Target flows, proposed steps and recommendations must read as proposals. In the diagram they are dashed.
- **Own your choices.** List the choices that were yours separately from what the user asked for, and say plainly where one conflicts with the rule. Do not justify a choice with an earlier phrase of the user's that did not cover it.
- **A passing check proves what it checked.** If results show two paths behave the same, say that they do not show the code is in the right place.
- **Keep everything needed to decide.** When restructuring an existing document, carry all of its content over; reorder and merge, do not drop.
- **Keep the structure.** The eight sections are the document. Do not add a box, a list or a section outside them to draw attention to something, such as the open questions; make the section that owns it easier to read instead.
- **Plain and short.** No emojis. Numbers with their unit and what they count. Detail belongs in Evidence.

## The diagram

- Inline SVG in the page, styled by the template's classes so it follows light and dark mode.
- One box per component, with a short sub-label of what it owns.
- Number the arrows and explain each number in an ordered list under the diagram. Do not put sentences on arrows.
- Solid arrows are built. Dashed arrows in the accent colour are target only, and their list entry starts with "Target, not built:".
- Route arrows so they do not cross: stack components in a column and run the long calls along the outside.

## Step 3: Render and look

Render the page once and read the image before showing the document:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --window-size=1100,1500 --screenshot=/tmp/arch-review.png "file://<absolute path of the document>"
```

This captures the top 1,500 pixels; raise the height to see further down. Check that the diagram's arrows and numbers are where you meant them, that links are readable, and that no table overflows.

## Step 4: Review in Crit

Save the document in the repository's reports or docs folder, named with the date. Do not commit it unless asked.

Invoke the `crit` skill with the document's path and follow its loop: wait for the review, answer each comment in Crit, edit the document where a comment asks for it.

- A question in a comment is discussion. Answer it; do not build on it.
- When the user answers a decision, record it with its date in the Design section, update the piece's row in "Build against target", and turn its row in the questions table CLOSED.
- When the review measures a build against a source document (step 1), write each answered decision into that document in the same round: change the rule, scope or behaviour it affects, and mark the question answered with its date. Say in the reply which sections of the source changed. If an answer conflicts with the source, update the source; the review records the decision, the source carries it forward.
- Then write the next round from the answers: the decisions they unblocked, and any new question an answer raised. Look up the facts those questions need before writing them.
- A row the user did not answer stays OPEN and unchanged. They answer some now and others later.
- A finished review with no comments approves the document only. It is not a go to change code, commit or deploy. Propose the first build step and wait.
