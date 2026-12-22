# Mechanical engineering drawing package

Created by JP226Prints.

A skill that has an AI assistant prepare or review a mechanical drawing package: views, dimensions, ISO GPS GD&T, bill of materials, manufacturing specification, inspection plan and validation report.

It is built to avoid the usual failure, a good-looking drawing with made-up numbers. Missing data is marked `TBD`, every value is tagged with where it came from, and the assistant cannot mark a drawing approved without a named approver.

## Install

Copy the whole `jp226-mechanical-drawing-package` folder into your tool's skills location. In a tool without skills, paste the body of `SKILL.md` into the instructions and upload the files in `references/`.

To project views from a STEP model you also need Python with `cadquery` and `ezdxf`.

## Examples

- "Make a drawing package for this bracket. STEP file attached, 6061-T6, CNC machined, third angle."
- "I need a drawing for a moulded PC/ABS enclosure with a snap-fit lid." The assistant asks for the missing data first.
- "Review this drawing for datum, GD&T and tolerance problems before design review."

## What to expect

- It asks questions before drawing.
- Without a model or real dimensions, you get a concept or preliminary package with open items, not a manufacturing drawing.
- DWG and native CAD files need tools the assistant often does not have.
- The view script does not make sections, details, exploded views, dimensions or title blocks. The assistant adds those, and you must check them.

## Not professional advice

Output must be checked by a competent engineer. It does not replace design approval, supplier confirmation or physical inspection. Paid standards are not included.

## Supporting a good cause

This skill is free to use. A good cause, if you choose: if it helps you, please consider a voluntary donation to our Variety fundraising team, The Fast and the Fossilized. Donations are entirely optional and do not unlock anything.

- [Donate to The Fast and the Fossilized](https://www.variety4wdqld.com.au/t/thefastandthefossilized)
- [JP226 Creative Studio](https://jp226creativestudio.au)
- [JP226Prints](https://jp226prints.au)
- [JP226 Prompt Library](https://jp226prompts.au)

Donations are made on the fundraising page for the 2026 Variety 4WD Adventure. We do not collect or handle donations.

## Licence

MIT. Use, change and share freely.
