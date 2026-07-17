# Comprehensive character census protocol

Use this protocol whenever a narrative work is turned into a relationship map. The goal is not to remember the important cast; it is to build an auditable census of the people who appear in the selected edition.

## 1. Define the denominator before extraction

Write a corpus manifest before collecting names:

- exact work, edition, installment, translation, and chapter or scene range;
- whether the corpus is public domain, supplied by the user, officially licensed, or reference-only;
- total chapters, scenes, episodes, or other auditable segments;
- inclusions and exclusions used to define an appearing character.

Count a distinct entity in the appearing-character denominator when the canonical text or audiovisual work does at least one of the following:

- places the entity in a scene as an individually distinguishable person;
- gives the entity dialogue, an action, a reaction, or an individually described presence;
- identifies a named member of a group, even if that member appears only once;
- distinguishes an unnamed person by role and context, such as `城门军士甲` or `第二位报信丫鬟`.

Do not count these in the appearing denominator:

- historical, mythological, literary, or ancestral names used only in comparison or quotation;
- people who are only discussed and never enter a scene in the selected scope;
- undifferentiated crowds whose members cannot be separated from the evidence;
- authors, actors, translators, commentators, and production staff.

Keep `mentioned-only` people and `collective` crowds in separate layers. They enrich the map but do not inflate the appearing-character coverage denominator.

## 2. Choose the evidence route

### Full-corpus route

Use for public-domain works, user-supplied files, or officially accessible complete scripts and transcripts. This route can claim verified coverage.

### Reference-only route

Use when the work is copyrighted and no authorized full corpus is available. Combine official cast lists, publisher or studio pages, scholarly indexes, reputable encyclopedias, fan-maintained concordances with transparent sourcing, and adaptation credits.

Reference-only work may be extensive, but its denominator is unknown. Set `coverage.status` to `unknown` or `estimated`; never label it verified or claim 90% coverage. Ask the user for a legally obtained TXT, EPUB, PDF, subtitle file, or screenplay when they want a verified census.

Never obtain pirated ebooks, leaked scripts, unauthorized transcripts, torrents, or paywalled text through circumvention.

## 3. Create a seed register

Union at least two independent character lists before scanning the corpus. Preserve every candidate, including minor characters, named group members, servants, messengers, victims, witnesses, and one-scene roles.

Each raw candidate starts with:

- observed surface name;
- source and location;
- proposed canonical name;
- aliases, titles, kinship terms, ranks, and disguised identities;
- likely cluster, such as family, faction, school, geography, household, ship, unit, or timeline;
- status: `unreviewed`, `accepted`, `merged`, `mentioned-only`, `collective`, or `excluded`.

Do not delete rejected candidates. Keep the decision and reason in the audit trail.

## 4. Scan every segment independently

Audit the corpus chapter by chapter, scene by scene, or episode by episode. For each segment, record:

- every distinct person who appears;
- every new surface form, title, alias, or kinship label;
- individually distinguishable unnamed people;
- first and last appearance references;
- a short paraphrased evidence note, not a long quotation;
- relationships explicitly established or changed in that segment;
- group membership and changes of allegiance.

Use multiple passes because a single named-entity pass misses role phrases and aliases:

1. **Proper-name pass** — personal names, surnames, courtesy names, nicknames, codenames.
2. **Title and role pass** — ranks, offices, family terms, occupations, servant labels, unnamed individuals.
3. **Group-expansion pass** — expand every named collective into members when the work identifies them.
4. **Pronoun and alias pass** — resolve disguises, renamed characters, married names, repeated role descriptions, and translations.
5. **Tail pass** — inspect low-frequency candidates and chapters that contributed unusually few people.

## 5. Resolve identity without collapsing real people

Maintain a separate identity ledger. Merge two surface forms only when evidence supports that they are the same entity. Record the merge reason.

Pay special attention to:

- the same title held by different people at different times;
- identical surnames or given names;
- reincarnations, clones, twins, dream doubles, and alternate timelines;
- adaptations that merge or split original characters;
- anonymous roles that recur but cannot be proven identical.

When identity remains ambiguous, keep separate provisional records with lower confidence. A false merge damages coverage more than a clearly labeled unresolved duplicate.

## 6. Organize without inventing relationships

Clusters are visual containers, not person nodes. Use them for families, factions, schools, regions, households, courts, armies, workplaces, ships, and time periods.

Every appearing person must have at least one cluster and at least one appearance reference. A minor character does not need a relationship edge when the work does not establish one. Never invent a friendship, service relationship, or family link merely to connect an isolated node.

Use a primary cluster for layout and optional secondary clusters for cross-membership. Expand named collectives into their known members; keep an aggregate collective record only when individual members are not distinguishable.

## 7. Run reconciliation and saturation passes

After the first complete scan:

1. Search the corpus for every seed-register candidate not yet accepted.
2. Search every accepted canonical name and alias to find missed segments.
3. Compare cluster rosters against independent genealogies, cast lists, indexes, and concordances.
4. Review every segment with zero new people and every low-frequency candidate.
5. Run a second complete tail pass using the unresolved and excluded lists.

Stop only after two consecutive reconciliation passes each add less than 1% of the current appearing-character total. Store the addition count for both passes.

## 8. Calculate and label coverage honestly

For a full-corpus route:

```text
verified coverage = included appeared people / discovered appeared candidates
chapter audit coverage = audited segments / total segments
```

The map passes the comprehensive target only when:

- verified coverage is at least 0.90;
- chapter audit coverage is 1.00;
- two saturation passes each added less than 1%;
- every included appearing person has evidence and a primary cluster;
- unresolved candidates and exclusions are visible in the coverage report.

This is a defensible lower-bound estimate, not metaphysical proof that no person was missed. Phrase it as “verified against this edition and audit method.”

For a reference-only route, report counts but set coverage to unknown or estimated. Do not manufacture a denominator.

## 9. Required research artifacts

Keep these beside the final map:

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

The final `story-data.json` is the resolved presentation layer. The research files make the completeness claim reproducible and let later runs add missing people without restarting.
