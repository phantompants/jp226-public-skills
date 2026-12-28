# JP226 Public Skills

A collection of public AI skills that I create and share. Each skill is a reusable, general-purpose workflow for an AI assistant such as Claude or ChatGPT, kept in its own folder so you can take just the ones you want.

## What is in this repository

| Folder | What it is |
|---|---|
| [everyday-skills/](everyday-skills/README.md) | Everyday skills: research, review, writing, 3D printing, media, marketing, websites, small business, safety and working with AI. |
| [worth-a-look/](worth-a-look/README.md) | Links to other people's projects, by category. |
| [jp226-mechanical-drawing-package/](jp226-mechanical-drawing-package/README.md) | Prepares or reviews mechanical drawing packages with GD&T, BOM, inspection plan and validation report. |
| [home-assistant/](home-assistant/) | Skills for Home Assistant and home energy. |
| [workprompts-jp226-com/](workprompts-jp226-com/README.md) | Work Prompt Studio: 58 engineering consultancy skills, organised by work type. |
| [jp226-book-studio/](jp226-book-studio/SKILL.md) | Guides an author from book idea to publishing preparation inside their own AI conversation. |

### Home Assistant

- [ha-globird-aircon-switchbot](home-assistant/ha-globird-aircon-switchbot/README.md): a summer-mode plan for households with a solar battery on a GloBird-style plan. It sets minimum battery SOC targets every 30 minutes so the battery reaches the free-power window without grid import, while the aircon (SwitchBot, infrared or climate entity) keeps running. Advisory by default, summer only.

### Work Prompt Studio

[Browse 58 engineering consultancy skills by work type](workprompts-jp226-com/README.md). Each engineering filter has its own folder and skills subfolder. Cybersecurity workflows are excluded from the public collection.

Use [Work Prompt Studio](https://workprompts.jp226.com) to build personalised prompts, or use the skill versions for repeated workflows.

## Using a skill

Each skill is a folder with a `SKILL.md` file, and sometimes extra reference files, scripts or an `agents/` folder.

1. Open the skill's folder and read its README or `SKILL.md` first.
2. Copy the whole folder into your tool's skills location, or paste the body of `SKILL.md` into your assistant's instructions and upload any other files as knowledge.
3. Check the output before you rely on it.

Installation and runtime support depend on the target tool. Supply project material only within your approved AI environment.

## Notes

- Skills are shared as they are, with no warranty. They are written for general use and are not professional, legal, financial or engineering advice.
- Where a skill depends on local conditions, such as electricity plan windows, it says so and asks you to check your own documents.
- Earlier JP226 skills are also organised in [phantompants/AI/Skills](https://github.com/phantompants/AI/tree/main/Skills).
