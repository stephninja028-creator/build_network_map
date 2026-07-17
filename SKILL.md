---
name: build_network_map
description: Build a comprehensive, evidence-backed, self-contained interactive HTML character relationship network for any book, novel, story, film, TV series, play, myth, or narrative work. Use whenever the user asks for 人物关系图, 人物图谱, 角色关系, 完整人物名单, 全人物普查, network map, character map, cast census, or a work title whose people should be visualized. Default to exhaustive coverage: include minor and one-scene people, aliases, named group members, and individually distinguishable unnamed people. When a legal complete corpus is available, target at least 90% verified coverage of appearing people. Adapt the visual design to the work's cultural setting, genre, and emotional tone. Do not use for academic lineages, company org charts, or private social networks.
compatibility: Requires Python 3.9+; title-only requests require internet research.
---

# Build Network Map

Turn a narrative work into an auditable census of the people who enter it, then turn that census into a polished relationship network. A beautiful graph is not a substitute for coverage: major characters receive emphasis, while minor and one-scene people stay searchable and discoverable.

## Deliverable

Deliver one self-contained interactive HTML file that opens locally without a server, API key, font CDN, image host, or chart library. Keep the source JSON and research artifacts alongside it so the map can be revised without redoing research.

Only people or person-like characters become graph nodes. Organizations, places, objects, events, clues, dream layers, themes, and factions are visual clusters or context in a character card—not peer nodes.

The finished map must support search, semantic layers (`all`, `core`, `appeared`, `mentioned-only`), relationship filters, pan, zoom, reset, cluster navigation, a visible character card, incoming/outgoing relationship separation, aliases, appearance evidence, source links, and an honest coverage audit.

## 1. Resolve scope and research route

Infer the likely work, creator, medium, and edition from the title. Ask one concise question only when two interpretations are genuinely equally likely. For a franchise, map the named installment; if the user names only the franchise, map the main continuity and disclose that choice.

Read `references/completeness-protocol.md` before research and write the corpus manifest before creating records.

- **Full-corpus route:** public-domain work, user-supplied file, or authorized complete script/transcript. Audit every chapter, scene, episode, or other unit. Only this route may claim verified coverage.
- **Reference-only route:** title-only copyrighted work without an authorized corpus. Use at least two independent public character/plot references, label coverage `estimated` or `unknown`, and never invent a denominator or claim 90% coverage.

Never seek pirated ebooks, leaked screenplays, unauthorized transcripts, torrents, or reconstructed full text. For a copyrighted work where the user needs verified completeness, first make the best reference-only seed register, then explain that a legally obtained TXT, EPUB, PDF, subtitle, or script is needed for a full audit.

## 2. Run the exhaustive character census

Read `references/data-schema.md` and perform every pass in `references/completeness-protocol.md`. Do not choose a cast-size target: the edition and inclusion rule determine the count.

For each auditable unit, independently record and reconcile:

- named people, person-like beings, and identified group members;
- aliases, titles, ranks, kinship terms, disguises, translations, and uncertain identities;
- minor servants, messengers, witnesses, victims, officials, guards, villagers, and one-scene people;
- individually distinguishable unnamed actors, using stable descriptive labels;
- mentioned-only people and undifferentiated collectives as separate non-denominator layers.

Give every appearing person a primary cluster and traceable appearance evidence. Do not fabricate a relationship edge merely to make a minor person connected. Expand a named collective into members whenever the work identifies them; preserve the collective only when it adds context or members cannot be differentiated.

Importance changes emphasis, never inclusion. Keep ambiguous identities separate until evidence justifies a merge. Reconcile the census against at least two external sources, then run two further reconciliation passes. A verified full-corpus map can claim saturation only when each of those passes adds fewer than 1% of appearing people. Record unresolved and excluded candidates with reasons.

Use `family`, `love`, `friendship`, `mentor`, `ally`, `rival`, `conflict`, `authority`, `service`, `secret`, `betrayal`, `investigation`, `encounter`, and `other` consistently. For `from → to`, direct the edge from the actor, authority-holder, initiator, investigator, or betrayer toward the recipient. Use notes and confidence to explain ambiguity.

Create these research artifacts:

```text
story-maps/<safe-title>/
├── research/
│   ├── corpus-manifest.json
│   ├── chapter-ledger.jsonl
│   ├── identity-ledger.json
│   └── coverage-report.json
├── <safe-title>-story-data.json
└── <safe-title>-人物关系图.html
```

## 3. Direct the visual design

Write a specific `design` direction before building. Derive it from cultural setting, genre, emotional temperature, and narrative mechanics—not only a generic genre label.

| Work character | Motif | Shape | Visual language |
| --- | --- | --- | --- |
| Wuxia, classical legend, East Asian historical fantasy | `ink` | `seal` | paper, ink, mineral red, restrained gold |
| Mystery, noir, closed-room crime | `noir` | `diamond` | near-black, evidence yellow, warning red |
| Science fiction, cyberpunk, space opera | `cosmos` | `orb` | deep indigo, spectral cyan, orbital geometry |
| Romance, coming-of-age, family drama | `romance` | `card` | soft paper, intimate color, generous whitespace |
| Epic fantasy, myth, war chronicle | `epic` | `seal` | stone, parchment, heraldic accents |
| Children's story, fable, playful adventure | `whimsical` | `orb` | controlled bright palette, rounded forms |
| Realist drama or documentary | `archive` | `card` | editorial archive, neutral paper, evidence-led accents |

Use only 7-character hex colors. Keep contrast high, avoid copyrighted portraits/stills/covers/logos, make the tagline specific to the work, and keep the design rationale concise.

## 4. Build and validate

Run the bundled builder from the skill directory:

```bash
python3 <skill-dir>/scripts/build_story_map.py \
  --data story-maps/<safe-title>/<safe-title>-story-data.json \
  --output story-maps/<safe-title>/<safe-title>-人物关系图.html
```

Fix every validation error. The builder accepts up to 1,000 people and rejects unsupported coverage claims, unaudited verified corpora, missing appearance evidence, broken endpoints, duplicate IDs, invalid clusters, invalid colors, and invalid source references.

Before handoff, open or render the HTML when possible. Confirm that all node layers, search, filters, cards, relationship navigation, arrows, zoom/pan/reset, source links, coverage information, and mobile layout work. Confirm that only people are nodes and that reference-only maps do not claim verified completeness.

## Handoff

Lead with the HTML link, then state the resolved edition, corpus route, appearing-person count, mentioned-only count, relationship count, clusters, audited units, coverage status, and unresolved candidates. Flag spoilers. Do not make the user read JSON or audit files unless asked.

Example:

```text
已生成《红楼梦》全人物关系图：通行一百二十回本，逐回审计 120/120。

[打开互动关系图](</absolute/path/story-maps/红楼梦/红楼梦-人物关系图.html>)

收录：472 位实际出场人物、38 位仅被提及人物、12 个分区；核验覆盖率 94.4%，另有 9 个身份待确认。全图含剧透。
```
