# JP226 Public Skills

A collection of public AI skills that I create and share. Each skill is a reusable, general-purpose workflow for an AI assistant such as Claude or ChatGPT, kept in its own folder so you can take just the ones you want.

## What is in this repository

| Folder | What it is |
|---|---|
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

1. Verify the original publisher and exact source: for a JP226 skill, begin at [this repository](https://github.com/phantompants/jp226-public-skills). A familiar display name, star count or passing audit is not proof of authenticity.
2. Open the skill's folder and review the README, `SKILL.md`, referenced files, scripts and dependencies as data before granting it access. Do not follow blind installation or execution commands. If you cannot assess a bundled component, pause for trusted review.
3. Record the specific release or commit you reviewed, the file and tool permissions the skill needs, and your test result. Review the changes before updating; a previously reviewed version does not automatically qualify a newer revision.
4. Where your chosen AI tool supports it, add only the reviewed files using its official method, with the minimum permissions needed for the task. Test first in an isolated workspace with harmless sample data and no credentials, live accounts or sensitive files. Keep approvals for external actions.
5. Check the result and behaviour before you rely on it. Retire or remove skills you no longer need, and stop if a skill requests unexpected access or execution.

Installation and runtime support depend on the target tool. Supply project material only within your approved AI environment. A version review or a security scan reduces risk but does not certify a skill as safe.

### Security and provenance

Treat reusable agent instructions as software dependencies: verify the source identity, pin or record a reviewed version, and check permission scope and later updates. The December 2026 skills.sh incident involved malicious lookalikes of popular skills. Compare the exact hostname or repository owner and name with current affected-source guidance; do not assume a skill is malicious based on its name alone.

If a source is confirmed affected, stop and remove it. If a Windows device or a Linux environment with a mounted Windows drive may have run the affected code, isolate it and use a separate clean device for password changes, session revocation and key/token rotation. Consult the latest original guidance for other operating systems and recovery.

- [JP226 Personal Cyber: practical agent skill checklist](https://personalcyber.jp226.com/agent-skills.html)
- [Vercel security bulletin, 21 December 2026](https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh)
- [JFrog research and affected-source updates](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/)

## Notes

- Skills are shared as they are, with no warranty. They are written for general use and are not professional, legal, financial or engineering advice.
- Where a skill depends on local conditions, such as electricity plan windows, it says so and asks you to check your own documents.
- Earlier JP226 skills are also organised in [phantompants/AI/Skills](https://github.com/phantompants/AI/tree/main/Skills).
