# chris-skills

Antigravity custom agent skills repository.

## Included Skills

- `workspace-setup` (`.agents/skills/workspace-setup/`): Initializes a conversation workspace by creating a `yyyy-mm-dd, <주제>` folder, renaming the conversation session title, and maintaining `context.md`.

## Usage

- **Remote Agents**: Attach this repository (`cpuz158/chris-skills`) to a Remote project, and Antigravity will automatically load `.agents/skills/workspace-setup`.
- **Local**: Copy `.agents/skills/workspace-setup` into `~/.gemini/config/skills/` (global) or `<project>/.agents/skills/` (workspace).
