# Field guide for Product Passport

## Decision check

A Markdown summary is for human handover. Preserve the original export structure for re-import. Do not transmit a Passport automatically.

## Evidence record

For each important claim, assign one of these labels.

- Verified evidence — give the original URL or file and page, observation date, scope and relevant detail.
- User-entered — explain what the user supplied and whether it was independently checked.
- AI estimate — identify the calculation, inputs and limitations. Never invent sales or demand data.
- Assumption — state why it matters and how to test it.
- Needs verification — specify the missing record and who can confirm it.

Use official current sources for channel rules, rights and fees. If browsing is unavailable, request redacted extracts or provide a research plan. Never scrape marketplaces or bypass access controls. Refer uncertain legal or financial decisions to an appropriately qualified adviser.

## Passport 1.0 structure

Use string properties schemaVersion ("1.0"), id, name and category at the top level. The fields object maps keys such as audience, problem, description, workflow, price, studio and specification to strings. The checks object maps checklist keys to booleans. Keep prices as strings. Preserve the original keys and use the current published schema to confirm allowed fields and limits.
