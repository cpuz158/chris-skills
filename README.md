# chris-skills

Antigravity custom agent skills repository.

## Included Skills

- `workspace-setup` (`.agents/skills/workspace-setup/`): Initializes a conversation workspace by creating a `yyyy-mm-dd, <주제>` folder, renaming the conversation session title, and maintaining `context.md`.
- `pastel-sketch-diagram` (`.agents/skills/pastel-sketch-diagram/`): Generates 16:9 hand-drawn colored-pencil and soft-pastel sketchnote infographics with 10 layout archetypes and an open 3-axis color theme system (light, tinted, kraft, and dark chalkboard/blueprint grounds).

## Usage

- **Remote Agents**: Attach this repository (`cpuz158/chris-skills`) to a Remote project, and Antigravity will automatically load all skills under `.agents/skills/`.
- **Local**: Copy or symlink `.agents/skills/<skill-name>` into `~/.gemini/config/skills/` (global) or `<project>/.agents/skills/` (workspace).
