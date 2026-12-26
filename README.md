# India Visa and FRRO Guide

A Claude skill that answers questions about Indian visas and FRRO registration for foreigners: who must register and by when, stay limits, extensions, overstay penalties, exit permits, babies born in India, marriage, OCI cards, landlord reporting (Form III, formerly Form C), document checklists and letters.

**Unofficial.** This is not made, approved or endorsed by the Government of India, the FRRO or Anthropic.

> **Warning: this is not certified or legal advice.** Answers are written by AI and can be wrong, incomplete or out of date. Before you act on anything, check it with the authorities (the FRRO or an Indian embassy or consulate) or with legal counsel. The author and contributors take no responsibility for the correctness of the results, or for anything that happens because someone relied on them. You use this at your own risk.

If you advise other people, have a qualified person review each answer or letter before you pass it on, and tell them AI was used.

**Rules last checked: 24 to 26 December 2026.** Indian immigration rules changed several times in 2025 and 2026. The notes say how each rule was confirmed and where official sources disagree. If your copy is more than three months old, look for an update.

## Try asking

- "I arrived in India on 1 November 2026 on a two-year employment visa. By when must I register?"
- "I overstayed my visa by 45 days. What will it cost, and how do I leave?"
- "My baby was born in Goa and we are both British. What do we report, and when?"
- "Draft a letter to the FRRO explaining my late registration."

## Install

**Claude Code**

```
/plugin marketplace add doronsadeh/india-visa-frro
/plugin install india-visa-frro@doronsadeh-india-visa
```

To update later: `claude plugin update india-visa-frro@doronsadeh-india-visa`

**Claude on the web or desktop:** download `india-visa-frro-skill.zip` from this repository's Releases page and upload it under Customize > Skills. Code execution must be turned on in Settings > Capabilities. To update, upload the newer ZIP.

## What it runs and what it does with your data

- It is made only of instructions and reference notes. It contains no scripts or programs. Claude works out dates by following the written steps in `dates.md`, using its own code tool for the arithmetic when it has one.
- The skill itself collects, stores and sends nothing. Your conversation is handled by Claude under your own account's terms.
- It asks Claude to recheck changing rules on the web when a search tool is available, searching for the rule and never for names, passport numbers or personal circumstances.

## Privacy

The author receives none of your data. Read the full [Privacy policy](https://github.com/doronsadeh/india-visa-frro/blob/main/PRIVACY.md).

## If something goes wrong

- **The skill doesn't start:** mention "Indian visa" or "FRRO", or run `/india-visa-frro:india-visa-frro` in Claude Code.
- **A date looks wrong:** ask Claude to show the count step by step, and check it against a calendar. Counting is more reliable with code execution turned on.
- **A rule is wrong or out of date, or you have a security concern:** open an issue at https://github.com/doronsadeh/india-visa-frro/issues with a link to the official source. Never post passport numbers or other personal details there.

## License

MIT. See [LICENSE](LICENSE). The official rules and websites it refers to belong to their owners.
