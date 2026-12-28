# Set up a brain

Do this once. Ask only what you can't find out yourself, all in one message, with the first choice as the suggestion.

**1. Look for notes that already exist.** If a folder already has a `00-index.md` with projects, or the user has an Obsidian vault or notes repo, offer to use it. Keep everything that is there and add only what is missing.

**2. Agree on two things:**

- **Where it lives.** A **private GitHub repo** if they use more than one device, a phone or cloud sessions. A folder on the computer if they work on that computer only. Inside an existing vault or repo, use a folder of its own, such as `Brain/`.
- **How notes are saved.** Explain in plain words that this lets agents save without asking each time, and let them choose:
  - `files`: a plain folder, or one that Obsidian Sync, iCloud, Dropbox or a similar tool already syncs
  - `git-direct`: agents save straight to the main branch
  - `git-merge`: agents open a pull request and merge it themselves
  - `git-review`: the user approves every note

**3. Check that it is private.** For a repo, look up its visibility. If it is public, tell the user that anyone can read their notes, and wait for their answer before you write anything.

**4. Create what is missing:**

`brain.md`

```markdown
---
type: brain
save: <their choice>
---
# Brain settings
How agents use this folder: the ubrain skill.

## Rules from the user
<Only what they told you, such as their language or how they like reports. Otherwise "none yet".>
```

`00-index.md`

```markdown
---
type: index
---
# Brain index
One line per note: [[note]] — what it is. Update it whenever a note is added or renamed.
## Projects
## Knowledge
```

The folders `projects/`, `sessions/`, `knowledge/` and `archive/` appear with their first note.

**5. Help other agents find it.**

- On a computer that keeps its files, write the brain's full path into `~/.ubrain`.
- For cloud sessions and phones, give the user this line, filled in, to add to their Claude instructions or to a project's `CLAUDE.md` or `AGENTS.md`: `My brain is the folder <folder> in <owner/repo>. Use the ubrain skill.` A public project's file would show that repo's name to everyone, so for those suggest their personal instructions.

**6. Save and prove it.** Save the way they chose, then read `brain.md` back from where it is kept. Setup is done when that works. Tell the user where the brain is, and offer to add the project they are working on now.
