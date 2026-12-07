<p align="center">
  <img src="docs/banner.svg" alt="Whimsical Workflow Board: tell Claude how your work flows and get a clean, colour-coded map in Whimsical" width="100%">
</p>

<p align="center">
  <img alt="Claude Code skill" src="https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge">
  <img alt="Made for Whimsical" src="https://img.shields.io/badge/made%20for-Whimsical-4F46E5?style=for-the-badge">
  <img alt="Python 3.12 or newer" src="https://img.shields.io/badge/python-3.12%2B-2563EB?style=for-the-badge">
  <img alt="No extra packages" src="https://img.shields.io/badge/extra%20packages-none-16A34A?style=for-the-badge">
</p>

<p align="center">
  <a href="#-see-it-in-action">See it</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-shapes-and-colours">Shapes</a> ·
  <a href="#-get-started">Get started</a> ·
  <a href="#-whats-inside">What's inside</a>
</p>

---

## 👋 What is this?

This is a **skill** for Claude Code, which means it is a set of written instructions that teaches Claude how to do a new job well.

This skill teaches Claude to draw a **workflow** on a **Whimsical** board. A workflow is a series of steps that happen in a set order, such as "a meeting ends, the notes are saved, and then the team gets a message." Whimsical is an online whiteboard that people use to sketch diagrams, plans and processes.

You describe your workflow in everyday language, and Claude turns it into a tidy board. Every type of step gets its own shape and colour, so anyone can follow the whole process at a glance.

> [!TIP]
> You do not need any coding experience. If you can explain your process to a friend over coffee, you already know enough to use this skill.

---

## 👀 See it in action

**You type this:**

> Draw a Whimsical workflow for what happens after our weekly training call in Google Meet ends: make a new folder named with the date and topic, copy the video, the transcript and the summary into it, and then post a message in our Slack team channel.

**Claude draws this board for you:**

<p align="center">
  <img src="docs/example-board.svg" alt="Example board. Google Meet Ends leads to a Training event check. If no, ignore the event. If yes, extract the topic, create a dated folder, copy the recording, transcript and summary into it, then post to Slack." width="100%">
</p>

Read the board from left to right, the same way you would read a sentence. The dark box shows what starts everything, and the diamond asks a question with a yes or no answer. The three purple boxes all happen at the same time, and the green box on the far right is the final result.

---

## ⚙️ How it works

```mermaid
flowchart LR
    A["💬 You describe<br/>your workflow"] --> B["📝 Claude writes<br/>a plan of each step"]
    B --> C["📐 A script places<br/>every shape"]
    C --> D["🎨 Claude draws<br/>the board"]
    D --> E["🔍 Claude checks<br/>a picture of it"]
    E -->|"Looks wrong"| B
    E -->|"Looks right"| F["✅ You get<br/>the link"]
```

1. **You describe it.** Tell Claude what starts the workflow, what happens after that, and where everything ends up.
2. **Claude plans it.** Claude lists every step and chooses the right shape for each one, and it asks you a question first if an important detail is missing.
3. **A script does the maths.** A small program works out the exact spot for every shape and decides where each line of text should break.
4. **Claude draws it.** Claude builds the whole board in Whimsical in a single pass, using the positions the script worked out.
5. **Claude checks it.** Claude looks at a picture of the finished board and fixes any text that is cut off, any shapes that overlap, and any arrows that point at nothing.
6. **You get a link.** Claude sends you the link to your board and tells you about any step it had to add that you did not mention.

---

## 🎨 Shapes and colours

Every step on the board has a job and every job has its own look, so once you learn these ten shapes, you will be able to read any board that this skill creates.

<p align="center">
  <img src="docs/shape-key.svg" alt="Shape key: Start is a dark box, Step is a white box, Decision is a grey diamond, Approval is a green diamond, Analysis is a blue slanted box, Data is a yellow cylinder, Fan-out is a purple box, Output is a green box, Ignore is a dashed grey box, Stop is a red pill." width="100%">
</p>

The lines that connect the shapes follow the same idea, and their colour tells you which path the workflow takes:

| Line | Meaning |
|---|---|
| 🟢 Green line marked **yes** | The answer was yes |
| 🔴 Red line marked **no** | The answer was no |
| ⚪ Grey line | Go to the next step |
| ⚪ Dashed grey line | Go back and try an earlier step again |

There are a few extra shapes for less common jobs, such as a research step or an idea that is parked for later, and you can find all of them in [`references/style-key.md`](references/style-key.md).

---

## ✂️ Why not let Whimsical place the shapes?

Whimsical can arrange shapes on its own, but it often breaks text in awkward places. For example, it may split a date or a Slack channel name across two lines, which makes the board much harder to read.

This skill decides every line break itself, so names, dates and labels in brackets always stay together:

| Whimsical's own layout | This skill |
|---|---|
| Create folder [dd-mm-<br/>yy] {Topic} | Create folder<br/>[dd-mm-yy] {Topic} |
| Post to Slack #ai-<br/>team-training | Post to Slack<br/>#ai-team-training |
| AI Team Training (Google<br/>Drive) | AI Team Training<br/>(Google Drive) |

If a label is too long to fit inside its shape, the script stops and explains the problem instead of letting a messy board slip through.

---

## 🚀 Get started

### What you need

- [Claude Code](https://claude.com/claude-code), the AI assistant from Anthropic that can work with the files on your computer
- A [Whimsical](https://whimsical.com) account that is connected to Claude, so that Claude has permission to create boards for you
- Python 3.12 or newer, which you can download for free on most Mac and Windows computers

### Install the skill

Copy this repository into the folder where Claude Code keeps its skills by running this command:

```bash
git clone https://github.com/JoshOsullivan-au/whimsical-workflow-board.git ~/.claude/skills/whimsical-workflow-board
```

That is all you need to do, because Claude will find the new skill by itself the next time you start a session.

### Use it

Simply ask Claude for a workflow diagram in Whimsical, using your own words. Here are a few examples:

- *"Draw our new sales lead process as a Whimsical workflow, from the website form to the CRM."*
- *"Map this in Whimsical: an invoice email comes in, I approve it, then it goes into our accounts."*
- *"Rebuild my messy Whimsical flow so it looks clean."*

You do not have to mention the skill by name, because Claude recognises when you are asking for a workflow in Whimsical.

---

## 📦 What's inside

| File | What it does |
|---|---|
| [`SKILL.md`](SKILL.md) | The main steps Claude follows |
| [`references/style-key.md`](references/style-key.md) | Every shape, colour and line type, plus spacing rules |
| [`references/label-rules.md`](references/label-rules.md) | Rules for where text may and may not break |
| [`scripts/build_ops.py`](scripts/build_ops.py) | The script that places every shape and breaks every label |
| [`assets/example-spec.json`](assets/example-spec.json) | A full sample plan (the Google Meet board above) |
| [`evals/evals.json`](evals/evals.json) | Test cases used to check the skill works |

### Try the script on its own

The script does not need any extra packages, so you can run its built-in test straight away:

```bash
python3 scripts/build_ops.py --self-test
```

Next, turn the sample plan into the drawing instructions that Whimsical understands:

```bash
python3 scripts/build_ops.py assets/example-spec.json
```

If everything works, you will see a short message saying that 11 shapes and 12 connecting lines are ready.

---

## 💡 Tips for a great board

- **Start with the trigger.** Explain what kicks the workflow off, such as "someone fills in a form" or "a meeting ends."
- **Name every choice.** Whenever the process splits into two paths, say what should happen on yes and what should happen on no.
- **Say where things are saved.** Mention every folder, spreadsheet or document, because each one appears on the board as a yellow cylinder.
- **Keep step names short.** Two or three words per step reads best, and Claude moves longer details, like the full text of a message, into a small note beside the shape.
- **Edit by hand if you like.** If you tidy the board yourself, ask Claude to compare it with the original plan, so your changes can become new rules for next time.

---

<p align="center">
  Made by <strong>Josh O'Sullivan</strong> · Built for <a href="https://claude.com/claude-code">Claude Code</a> and <a href="https://whimsical.com">Whimsical</a>
</p>
