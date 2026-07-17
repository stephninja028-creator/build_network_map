# Build Network Map

`build_network_map` is a Codex skill for creating a comprehensive, evidence-backed, interactive HTML people-relationship map from a book, story, film, television series, play, myth, or other narrative work.

It is designed as a **character census**, not a small main-cast diagram. Minor servants, guards, witnesses, messengers, one-scene figures, aliases, named group members, and individually distinguishable unnamed people are retained as discoverable records.

## What it produces

- A single locally openable HTML relationship map—no server, API key, CDN, or chart library.
- A scalable, clustered network with search, filters, person cards, relationship navigation, pan and zoom.
- Separate views for all, core, appearing, and mentioned-only people.
- Research artifacts: corpus manifest, chapter/scene ledger, identity ledger, and coverage report.
- Design direction matched to the work: wuxia ink-and-seal, detective noir, science-fiction cosmos, family-drama editorial archive, and more.

## Coverage rule

When an authorized complete corpus is available, the skill audits every chapter, scene, or episode and targets at least 90% verified coverage of **appearing** people. It then runs two reconciliation passes before claiming saturation.

For a copyrighted title supplied only by name, it uses public references to create the broadest defensible census, labels coverage `estimated` or `unknown`, and never seeks unauthorized full text or pretends to have verified a denominator.

## Install

```bash
git clone https://github.com/stephninja028-creator/build_network_map.git \
  ~/.codex/skills/build_network_map
```

Restart Codex or start a new task after installation.

## Use

Ask naturally:

```text
生成《说岳全传》的完整人物关系图，所有出场人物都要收录。
```

```text
Make a comprehensive character relationship network for And Then There Were None.
```

The skill is intended for narrative people maps. Use a dedicated lineage or organization-chart workflow for academic lineages, company structures, or private social networks.

## Repository layout

```text
build_network_map/
├── SKILL.md                         # Workflow and product contract
├── assets/story-map-template.html   # Self-contained interactive UI template
├── scripts/build_story_map.py       # Schema validator and HTML builder
├── references/
│   ├── completeness-protocol.md     # Exhaustive census protocol
│   └── data-schema.md               # Input data contract
├── evals/                           # Evaluation prompts and fixture
└── tests/                           # Builder validation tests
```

## Develop and verify

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_story_map.py --data evals/fixtures/wuxia.json --validate-only
```

## License

[MIT](LICENSE)
