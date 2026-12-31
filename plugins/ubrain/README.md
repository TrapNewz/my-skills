# Ubrain

One memory for all your Claude chats. Every new chat normally starts from zero. With this skill, Claude reads where your project stands before it works, and writes down what it finished for the next chat.

Your notes are plain Markdown in a folder or private repo that **you** own. They also open in Obsidian.

## Start

1. Install `ubrain` from the `TrapNewz/my-skills` marketplace.
2. Type `/ubrain setup` and answer two questions.

## Use

| Type | What happens |
| --- | --- |
| `/ubrain` | Continue, or save what was just done |
| `/ubrain my-app` | Load the project "my-app" |
| `/ubrain full my-app` | Read everything about it first |
| `/ubrain log` | Save now |
| `/ubrain new my-app` | Start a new project |
| `/ubrain transcript` | Save this chat word for word (Claude Code) |

## Good to know

- It looks for skills that fit your project and suggests them. It works best with `find-skills`, from the same marketplace. Nothing is installed without your yes.
- **Keep your brain private.** It holds notes about your work. Setup checks this for GitHub repos.
- It needs a place where Claude can read and write files, such as Claude Code. In a chat without that, Claude gives you the note to paste in yourself.
