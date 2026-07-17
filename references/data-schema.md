# Comprehensive story relationship data schema

The builder consumes one UTF-8 JSON object. Read `completeness-protocol.md` before producing this file.

## Root structure

```json
{
  "work": {
    "title": "红楼梦",
    "creator": "曹雪芹",
    "kind": "长篇小说",
    "genre": "家族世情",
    "mood": "繁华与衰败"
  },
  "summary": "含剧透的全书范围说明。",
  "scope": {
    "mapMode": "comprehensive",
    "edition": "通行一百二十回本",
    "corpusAccess": "public-domain-full-text",
    "unitName": "回",
    "unitsTotal": 120,
    "unitsAudited": 120,
    "inclusionRule": "在所选版本中进入场景且可区分的人物。",
    "exclusionRule": "仅被引用的人名和不可区分的人群不计入出场分母。"
  },
  "coverage": {
    "status": "verified",
    "target": 0.9,
    "discoveredAppeared": 500,
    "includedAppeared": 470,
    "mentionedOnly": 40,
    "collectives": 12,
    "unresolved": 18,
    "passAdditions": [3, 2],
    "denominatorMethod": "逐回普查、别名合并、双源名单反查与两轮尾部扫漏。",
    "notes": "覆盖率只针对该版本和该审计口径。"
  },
  "clusters": [
    {
      "id": "rongguo-house",
      "name": "荣国府",
      "type": "household",
      "description": "贾府主要家庭与仆役系统。",
      "parentId": ""
    }
  ],
  "people": [
    {
      "id": "jia-baoyu",
      "name": "贾宝玉",
      "aliases": ["宝玉", "怡红公子"],
      "entityKind": "named-person",
      "presence": "appeared",
      "gender": "male",
      "role": "核心主人公",
      "group": "荣国府",
      "clusterIds": ["rongguo-house"],
      "description": "人物在全书中的作用。",
      "importance": 5,
      "firstAppearance": "第3回",
      "lastAppearance": "第120回",
      "appearanceRefs": ["第3回", "第5回", "第120回"],
      "evidence": [
        {
          "ref": "第3回",
          "kind": "appears",
          "note": "进入场景并与黛玉相见。",
          "sourceIndex": 0
        }
      ]
    }
  ],
  "relationships": [
    {
      "id": "relation-1",
      "from": "jia-baoyu",
      "to": "lin-daiyu",
      "type": "love",
      "label": "木石前盟",
      "detail": "关系如何建立或改变。",
      "confidence": 5,
      "sourceIndexes": [0],
      "evidenceRefs": ["第3回", "第32回"]
    }
  ],
  "sources": [
    {
      "title": "Public-domain corpus",
      "url": "https://example.com/story",
      "why": "逐章人物普查与关系核对。"
    }
  ],
  "sourceNote": "版本、剧透、版权来源和覆盖率说明。",
  "design": {
    "styleName": "金陵旧册",
    "tagline": "每一个名字，都曾进入故事",
    "motif": "romance",
    "shape": "card",
    "palette": {
      "background": "#e8ddcf",
      "surface": "#f7f0e5",
      "ink": "#2b2a31",
      "muted": "#756b65",
      "accent": "#8e2f4a",
      "accent2": "#385f5b",
      "line": "#b9aa9c"
    },
    "rationale": "通过分区册页容纳完整人物名录。"
  }
}
```

`name` and every item in `aliases` form a global identity-label namespace. The same
normalized label must not belong to two person records. Merge proven aliases. For
real homonyms, disambiguate the canonical display names, for example `周氏（贾芹母）`
and `周氏（贾政妾）`, while retaining evidence for both identities.

## Required root fields

- `work`, `summary`, `scope`, `coverage`, `clusters`, `people`, `relationships`, `sources`, `sourceNote`, `design`.
- `scope.mapMode` is `comprehensive` for the default skill workflow.
- `scope.corpusAccess` is one of `public-domain-full-text`, `user-supplied-full-text`, `licensed-full-text`, or `reference-only`.
- `coverage.status` is `verified`, `estimated`, or `unknown`.

## Character rules

- Use 3–1000 people. Completeness, not a target count, determines when to stop.
- IDs match `^[a-z0-9][a-z0-9_-]*$` and are unique.
- `entityKind` is `named-person`, `unnamed-individual`, or `collective`.
- `presence` is `appeared` or `mentioned-only`.
- `gender` is `female`, `male`, `nonbinary`, `other`, or `unknown`.
- `clusterIds` contains one or more valid cluster IDs; the first is the primary visual cluster.
- Importance is an integer from 1 to 5. Importance affects emphasis, never inclusion.
- Every `appeared` person has `firstAppearance`, at least one `appearanceRefs` entry, and at least one evidence item with `kind: "appears"`.
- A `mentioned-only` person may use `kind: "mentioned"` and is excluded from the appearing coverage denominator.
- Distinct unnamed individuals receive stable descriptive IDs and names. Do not split an undifferentiated crowd into imaginary people.
- Minor people do not require relationship edges. Cluster membership and appearance evidence are sufficient.

## Cluster rules

- Cluster IDs use the same ASCII ID format and are unique.
- Types can include `family`, `household`, `faction`, `school`, `region`, `court`, `army`, `workplace`, `ship`, `timeline`, or `other`.
- `parentId` is empty or points to another cluster.
- Clusters are layout containers, not person nodes.

## Relationship rules

- Endpoints refer to person IDs and do not self-link.
- Types are `family`, `love`, `friendship`, `mentor`, `ally`, `rival`, `conflict`, `authority`, `service`, `secret`, `betrayal`, `investigation`, `encounter`, or `other`.
- Confidence is an integer from 1 to 5.
- `sourceIndexes` contains valid zero-based source references.
- `evidenceRefs` contains chapter, scene, episode, page, or timestamp references when available.
- Use person-to-person edges only. Membership belongs in `clusterIds`.

## Coverage rules

- `target` is normally `0.9`.
- `includedAppeared / discoveredAppeared` is the reported appeared-character coverage.
- `includedAppeared` must equal the number of people whose `presence` is `appeared`.
- `mentionedOnly` and `collectives` must match their respective people counts.
- Verified status requires a full-corpus access mode, all units audited, coverage at or above target, and two `passAdditions` values each below 1% of `includedAppeared`.
- Reference-only work cannot use `verified` status. Its percentage is unknown unless an external denominator is explicitly documented.
- `unresolved` counts candidate identities awaiting a decision; explain them in the separate coverage report.

## Design rules

- Motifs: `ink`, `noir`, `cosmos`, `romance`, `archive`, `epic`, `whimsical`.
- Shapes: `seal`, `diamond`, `orb`, `card`.
- Every palette value is a full six-digit hex color such as `#1c2023`.
