# BCN Roast Room

Bring Banks an idea or a hard decision, and a council of AI advisors argues it out, then gives a scored verdict (GO, GO WITH CONDITIONS, RESHAPE, WAIT or DON'T DO IT), the reasoning, the strongest objection and next steps. A local web page shows the council around a table and turns the verdict into a PDF.

Built on [Roast Room](https://github.com/nateherkai/roast-room) by AI Automation Society (MIT, see `LICENSE`), adapted for BCN.

## Who sits at the table

**Three BCN seats**, built only from BCN's own files. They are composites, not real people:

| Seat | Owns the question | Built from |
|---|---|---|
| Member | Would a BCN member actually use this, trust it, and pay for it, and does it get them hired? | The 565 intake-survey answers, the survey findings, the community-group insights |
| Employer | Would an Alberta employer reply, trust BCN Talent, and pay a fee for this? | The capability statement, outreach rules, target roles and towns |
| Guardrails | Does this break a law, a promise to members or employers, or one of Banks's locked rules, and could it hurt BCN's name? | `CLAUDE.md`, `context/BCN_MASTER.md`, the CASL and privacy rules |

Member and Guardrails sit on every council. Employer sits whenever the idea touches BCN Talent or employers. A Guardrails "ruin risk" (a privacy, CASL, claims, immigration or licensing problem) caps the verdict until the plan includes a fix.

**Twelve business advisors**, simulations built from public work: Bezos, Paul Graham, Hormozi, Gary Vaynerchuk, Dan Martell, Gino Wickman, Buffett, plus Naval Ravikant, Codie Sanchez, Leila Hormozi, Sara Blakely and Elon Musk on call.

The default board is Member, Employer, Guardrails, Graham, Hormozi, Martell and Buffett. For each idea the Chair recommends a board and Banks confirms it.

## Run a roast

1. Optional, to watch it live: `npm start --prefix roast_room`, then open http://localhost:4730. Needs Node 20 or newer, nothing else.
2. In Claude Code, in the BCN repo: `/roast-room` and the idea.
3. Answer the Chair's questions, then pick the board.
4. Read the short verdict in chat. The full report is in `roast_room/sessions/<date>-<idea>/verdict.md`, and **Download PDF** in the room makes a PDF.

The Chair reads `CLAUDE.md` and `context/BCN_MASTER.md` first, so the brief already has BCN's real numbers and decisions. Give it what those files don't have:

- the idea in one line, and the options (doing nothing counts)
- what it would cost: money and Banks's hours
- what success looks like, and by when
- which way you're leaning, and why

Example:

```
/roast-room Should BCN run a paid AML interview bootcamp? Options: a 4-week cohort,
paid one-on-one prep only, or don't. Success is 10 paying members by March.
I'm leaning toward the cohort.
```

Other ways to run it:

- `/roast-room --quick ...` four advisors, two rounds. Best for most ideas; uses far less of the plan.
- `/roast-room ask member ...` one answer from one seat (any seat: `member`, `employer`, `guardrails`, `buffett`, ...).
- `/roast-room --seats member,guardrails,hormozi ...` only those seats.
- `/roast-room board` shows or changes the default board.
- `/newroaster <name>` builds a new advisor from a person's public work. It needs network access to fetch their essays and talks.

A full council is three sub-agent runs per seat (21 for seven seats), so use `--quick` unless the decision is expensive or hard to undo.

## Rules

- Banks makes the final call. The council advises.
- Sessions stay out of git (`roast_room/.gitignore`). They can hold BCN numbers that aren't cleared for public use, so nothing from a session goes public until Banks confirms it.
- The BCN seats are only as current as their source files. When the survey, `CLAUDE.md` or the master file changes in a way that matters, update the matching brain in `.claude/skills/roast-room/brains/` (`bcn-member`, `alberta-employer`, `bcn-guardrails`).

## What's where

| Path | What |
|---|---|
| `.claude/skills/roast-room/` | The council skill: protocol, prompts, scoring, report template, roster and brains |
| `.claude/skills/newroaster/` | Builds a new advisor |
| `.claude/agents/council-*.md` | One agent per seat |
| `roast_room/app/` | The room: a zero-dependency Node server, the web page and the PDF builder |
| `roast_room/sessions/` | Councils (kept out of git) and three examples from the original project |

The business advisors are simulations built from public work. They are not the people, don't speak for them, and none of them is affiliated with or endorses BCN. The PDF builder bundles [jsPDF](https://github.com/parallax/jsPDF) (MIT) and [Montserrat](https://github.com/JulietaUla/Montserrat) (SIL Open Font License).
