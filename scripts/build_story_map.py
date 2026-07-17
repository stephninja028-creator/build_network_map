#!/usr/bin/env python3
"""Validate story relationship data and build a standalone interactive HTML map."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any


SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE = SKILL_DIR / "assets" / "story-map-template.html"
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
HEX_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")
URL_PATTERN = re.compile(r"^https?://", re.I)
RELATION_TYPES = {
    "family", "love", "friendship", "mentor", "ally", "rival", "conflict",
    "authority", "service", "secret", "betrayal", "investigation", "encounter", "other",
}
MOTIFS = {"ink", "noir", "cosmos", "romance", "archive", "epic", "whimsical"}
SHAPES = {"seal", "diamond", "orb", "card"}
PALETTE_KEYS = {"background", "surface", "ink", "muted", "accent", "accent2", "line"}
CORPUS_ACCESS = {
    "public-domain-full-text", "user-supplied-full-text", "licensed-full-text", "reference-only",
}
COVERAGE_STATUS = {"verified", "estimated", "unknown"}
ENTITY_KINDS = {"named-person", "unnamed-individual", "collective"}
PRESENCE_TYPES = {"appeared", "mentioned-only"}
GENDERS = {"female", "male", "nonbinary", "other", "unknown"}
EVIDENCE_KINDS = {"appears", "mentioned", "identity", "relationship"}


class ValidationError(Exception):
    pass


def identity_label_key(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[\s\-_·・,，、。'\"‘’“”（）()\[\]【】/]+", "", normalized)


def require_string(value: Any, path: str, errors: list[str], *, allow_empty: bool = False) -> str:
    if not isinstance(value, str):
        errors.append(f"{path} must be a string")
        return ""
    clean = value.strip()
    if not clean and not allow_empty:
        errors.append(f"{path} must not be empty")
    return clean


def require_object(value: Any, path: str, errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        errors.append(f"{path} must be an object")
        return {}
    return value


def require_list(value: Any, path: str, errors: list[str]) -> list[Any]:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return []
    return value


def validate_data(data: Any) -> list[str]:
    errors: list[str] = []
    root = require_object(data, "root", errors)

    work = require_object(root.get("work"), "work", errors)
    for field in ("title", "creator", "kind", "genre", "mood"):
        require_string(work.get(field), f"work.{field}", errors)
    require_string(root.get("summary"), "summary", errors)
    require_string(root.get("sourceNote"), "sourceNote", errors, allow_empty=True)

    scope = require_object(root.get("scope"), "scope", errors)
    map_mode = require_string(scope.get("mapMode"), "scope.mapMode", errors)
    if map_mode and map_mode != "comprehensive":
        errors.append("scope.mapMode must be comprehensive")
    for field in ("edition", "unitName", "inclusionRule", "exclusionRule"):
        require_string(scope.get(field), f"scope.{field}", errors)
    corpus_access = require_string(scope.get("corpusAccess"), "scope.corpusAccess", errors)
    if corpus_access and corpus_access not in CORPUS_ACCESS:
        errors.append(f"scope.corpusAccess must be one of: {', '.join(sorted(CORPUS_ACCESS))}")
    units_total = scope.get("unitsTotal")
    units_audited = scope.get("unitsAudited")
    if not isinstance(units_total, int) or isinstance(units_total, bool) or units_total < 1:
        errors.append("scope.unitsTotal must be a positive integer")
    if not isinstance(units_audited, int) or isinstance(units_audited, bool) or units_audited < 0:
        errors.append("scope.unitsAudited must be a non-negative integer")
    elif isinstance(units_total, int) and units_audited > units_total:
        errors.append("scope.unitsAudited must not exceed scope.unitsTotal")

    coverage = require_object(root.get("coverage"), "coverage", errors)
    coverage_status = require_string(coverage.get("status"), "coverage.status", errors)
    if coverage_status and coverage_status not in COVERAGE_STATUS:
        errors.append(f"coverage.status must be one of: {', '.join(sorted(COVERAGE_STATUS))}")
    target = coverage.get("target")
    if not isinstance(target, (int, float)) or isinstance(target, bool) or not 0.9 <= target <= 1:
        errors.append("coverage.target must be a number from 0.9 to 1")
    coverage_counts: dict[str, int] = {}
    for field in ("discoveredAppeared", "includedAppeared", "mentionedOnly", "collectives", "unresolved"):
        value = coverage.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            errors.append(f"coverage.{field} must be a non-negative integer")
        else:
            coverage_counts[field] = value
    discovered = coverage_counts.get("discoveredAppeared", 0)
    included = coverage_counts.get("includedAppeared", 0)
    if included > discovered:
        errors.append("coverage.includedAppeared must not exceed coverage.discoveredAppeared")
    require_string(coverage.get("denominatorMethod"), "coverage.denominatorMethod", errors)
    require_string(coverage.get("notes"), "coverage.notes", errors, allow_empty=True)
    pass_additions = require_list(coverage.get("passAdditions"), "coverage.passAdditions", errors)
    for index, addition in enumerate(pass_additions):
        if not isinstance(addition, int) or isinstance(addition, bool) or addition < 0:
            errors.append(f"coverage.passAdditions[{index}] must be a non-negative integer")
    if coverage_status == "verified":
        if corpus_access == "reference-only":
            errors.append("reference-only corpus access cannot use verified coverage")
        if isinstance(units_total, int) and units_audited != units_total:
            errors.append("verified coverage requires every corpus unit to be audited")
        if not discovered or not isinstance(target, (int, float)) or included / discovered < target:
            errors.append("verified appeared-character coverage must meet coverage.target")
        if len(pass_additions) < 2:
            errors.append("verified coverage requires two saturation-pass addition counts")
        elif included and any(addition / included >= 0.01 for addition in pass_additions[-2:]):
            errors.append("the final two saturation passes must each add less than 1% of included people")

    clusters = require_list(root.get("clusters"), "clusters", errors)
    if not clusters:
        errors.append("clusters must not be empty")
    cluster_ids: set[str] = set()
    cluster_parents: list[tuple[int, str, str]] = []
    for index, raw_cluster in enumerate(clusters):
        cluster = require_object(raw_cluster, f"clusters[{index}]", errors)
        cluster_id = require_string(cluster.get("id"), f"clusters[{index}].id", errors)
        if cluster_id and not ID_PATTERN.match(cluster_id):
            errors.append(f"clusters[{index}].id must match {ID_PATTERN.pattern}")
        if cluster_id in cluster_ids:
            errors.append(f"duplicate cluster id: {cluster_id}")
        cluster_ids.add(cluster_id)
        for field in ("name", "type", "description"):
            require_string(cluster.get(field), f"clusters[{index}].{field}", errors)
        parent_id = require_string(cluster.get("parentId"), f"clusters[{index}].parentId", errors, allow_empty=True)
        cluster_parents.append((index, cluster_id, parent_id))
    for index, cluster_id, parent_id in cluster_parents:
        if parent_id and parent_id not in cluster_ids:
            errors.append(f"clusters[{index}].parentId references unknown cluster: {parent_id}")
        if parent_id and parent_id == cluster_id:
            errors.append(f"clusters[{index}] must not be its own parent")

    sources = require_list(root.get("sources"), "sources", errors)
    if len(sources) < 2:
        errors.append("sources must contain at least two public sources")
    for index, raw_source in enumerate(sources):
        source = require_object(raw_source, f"sources[{index}]", errors)
        require_string(source.get("title"), f"sources[{index}].title", errors)
        source_url = require_string(source.get("url"), f"sources[{index}].url", errors)
        if source_url and not URL_PATTERN.match(source_url):
            errors.append(f"sources[{index}].url must start with http:// or https://")
        require_string(source.get("why"), f"sources[{index}].why", errors)

    people = require_list(root.get("people"), "people", errors)
    if not 3 <= len(people) <= 1000:
        errors.append("people must contain between 3 and 1000 characters")
    person_ids: set[str] = set()
    identity_label_owners: dict[str, tuple[str, str]] = {}
    appeared_count = 0
    mentioned_count = 0
    collective_count = 0
    for index, raw_person in enumerate(people):
        person = require_object(raw_person, f"people[{index}]", errors)
        person_id = require_string(person.get("id"), f"people[{index}].id", errors)
        if person_id and not ID_PATTERN.match(person_id):
            errors.append(f"people[{index}].id must match {ID_PATTERN.pattern}")
        if person_id in person_ids:
            errors.append(f"duplicate person id: {person_id}")
        person_ids.add(person_id)
        name = require_string(person.get("name"), f"people[{index}].name", errors)
        for field in ("role", "group", "description"):
            require_string(person.get(field), f"people[{index}].{field}", errors, allow_empty=field == "group")
        aliases = require_list(person.get("aliases"), f"people[{index}].aliases", errors)
        identity_labels = [(name, f"people[{index}].name")]
        for alias_index, alias in enumerate(aliases):
            clean_alias = require_string(alias, f"people[{index}].aliases[{alias_index}]", errors)
            identity_labels.append((clean_alias, f"people[{index}].aliases[{alias_index}]"))
        seen_person_labels: set[str] = set()
        for label, label_path in identity_labels:
            label_key = identity_label_key(label)
            if not label_key or label_key in seen_person_labels:
                continue
            seen_person_labels.add(label_key)
            prior = identity_label_owners.get(label_key)
            if prior and prior[0] != person_id:
                errors.append(
                    f"{label_path} identity label {label!r} is already owned by {prior[1]}; "
                    "merge aliases or disambiguate real homonyms"
                )
            else:
                identity_label_owners[label_key] = (person_id, label_path)
        entity_kind = require_string(person.get("entityKind"), f"people[{index}].entityKind", errors)
        if entity_kind and entity_kind not in ENTITY_KINDS:
            errors.append(f"people[{index}].entityKind is unsupported: {entity_kind}")
        presence = require_string(person.get("presence"), f"people[{index}].presence", errors)
        if presence and presence not in PRESENCE_TYPES:
            errors.append(f"people[{index}].presence is unsupported: {presence}")
        gender = require_string(person.get("gender"), f"people[{index}].gender", errors)
        if gender and gender not in GENDERS:
            errors.append(f"people[{index}].gender is unsupported: {gender}")
        if entity_kind == "collective":
            collective_count += 1
        elif presence == "appeared":
            appeared_count += 1
        elif presence == "mentioned-only":
            mentioned_count += 1
        person_cluster_ids = require_list(person.get("clusterIds"), f"people[{index}].clusterIds", errors)
        if not person_cluster_ids:
            errors.append(f"people[{index}].clusterIds must not be empty")
        for cluster_index, cluster_id in enumerate(person_cluster_ids):
            cluster_value = require_string(cluster_id, f"people[{index}].clusterIds[{cluster_index}]", errors)
            if cluster_value and cluster_value not in cluster_ids:
                errors.append(f"people[{index}].clusterIds references unknown cluster: {cluster_value}")
        importance = person.get("importance")
        if not isinstance(importance, int) or isinstance(importance, bool) or not 1 <= importance <= 5:
            errors.append(f"people[{index}].importance must be an integer from 1 to 5")
        first_appearance = require_string(
            person.get("firstAppearance"), f"people[{index}].firstAppearance", errors,
            allow_empty=presence == "mentioned-only",
        )
        require_string(person.get("lastAppearance"), f"people[{index}].lastAppearance", errors, allow_empty=True)
        appearance_refs = require_list(person.get("appearanceRefs"), f"people[{index}].appearanceRefs", errors)
        for ref_index, ref in enumerate(appearance_refs):
            require_string(ref, f"people[{index}].appearanceRefs[{ref_index}]", errors)
        evidence_items = require_list(person.get("evidence"), f"people[{index}].evidence", errors)
        has_appearance_evidence = False
        for evidence_index, raw_evidence in enumerate(evidence_items):
            evidence = require_object(raw_evidence, f"people[{index}].evidence[{evidence_index}]", errors)
            require_string(evidence.get("ref"), f"people[{index}].evidence[{evidence_index}].ref", errors)
            evidence_kind = require_string(
                evidence.get("kind"), f"people[{index}].evidence[{evidence_index}].kind", errors,
            )
            if evidence_kind and evidence_kind not in EVIDENCE_KINDS:
                errors.append(f"people[{index}].evidence[{evidence_index}].kind is unsupported: {evidence_kind}")
            if evidence_kind == "appears":
                has_appearance_evidence = True
            require_string(evidence.get("note"), f"people[{index}].evidence[{evidence_index}].note", errors)
            source_index = evidence.get("sourceIndex")
            if not isinstance(source_index, int) or isinstance(source_index, bool) or not 0 <= source_index < len(sources):
                errors.append(f"people[{index}].evidence[{evidence_index}].sourceIndex is invalid: {source_index}")
        if presence == "appeared" and entity_kind != "collective":
            if not first_appearance:
                errors.append(f"people[{index}] appeared but has no firstAppearance")
            if not appearance_refs:
                errors.append(f"people[{index}] appeared but has no appearanceRefs")
            if not has_appearance_evidence:
                errors.append(f"people[{index}] appeared but has no appears evidence")

    if coverage_counts.get("includedAppeared") != appeared_count:
        errors.append(f"coverage.includedAppeared must equal appeared people count: {appeared_count}")
    if coverage_counts.get("mentionedOnly") != mentioned_count:
        errors.append(f"coverage.mentionedOnly must equal mentioned-only people count: {mentioned_count}")
    if coverage_counts.get("collectives") != collective_count:
        errors.append(f"coverage.collectives must equal collective people count: {collective_count}")

    relationships = require_list(root.get("relationships"), "relationships", errors)
    relation_ids: set[str] = set()
    for index, raw_relation in enumerate(relationships):
        relation = require_object(raw_relation, f"relationships[{index}]", errors)
        relation_id = require_string(relation.get("id"), f"relationships[{index}].id", errors)
        if relation_id and not ID_PATTERN.match(relation_id):
            errors.append(f"relationships[{index}].id must match {ID_PATTERN.pattern}")
        if relation_id in relation_ids:
            errors.append(f"duplicate relationship id: {relation_id}")
        relation_ids.add(relation_id)
        source_id = require_string(relation.get("from"), f"relationships[{index}].from", errors)
        target_id = require_string(relation.get("to"), f"relationships[{index}].to", errors)
        if source_id not in person_ids:
            errors.append(f"relationships[{index}].from references unknown person: {source_id}")
        if target_id not in person_ids:
            errors.append(f"relationships[{index}].to references unknown person: {target_id}")
        if source_id and source_id == target_id:
            errors.append(f"relationships[{index}] must not link a person to themselves")
        relation_type = require_string(relation.get("type"), f"relationships[{index}].type", errors)
        if relation_type and relation_type not in RELATION_TYPES:
            errors.append(f"relationships[{index}].type is unsupported: {relation_type}")
        for field in ("label", "detail"):
            require_string(relation.get(field), f"relationships[{index}].{field}", errors)
        confidence = relation.get("confidence")
        if not isinstance(confidence, int) or isinstance(confidence, bool) or not 1 <= confidence <= 5:
            errors.append(f"relationships[{index}].confidence must be an integer from 1 to 5")
        source_indexes = require_list(relation.get("sourceIndexes"), f"relationships[{index}].sourceIndexes", errors)
        for source_index in source_indexes:
            if not isinstance(source_index, int) or isinstance(source_index, bool) or not 0 <= source_index < len(sources):
                errors.append(f"relationships[{index}].sourceIndexes contains invalid index: {source_index}")
        evidence_refs = require_list(relation.get("evidenceRefs"), f"relationships[{index}].evidenceRefs", errors)
        for evidence_index, evidence_ref in enumerate(evidence_refs):
            require_string(evidence_ref, f"relationships[{index}].evidenceRefs[{evidence_index}]", errors)

    design = require_object(root.get("design"), "design", errors)
    for field in ("styleName", "tagline", "rationale"):
        require_string(design.get(field), f"design.{field}", errors)
    motif = require_string(design.get("motif"), "design.motif", errors)
    if motif and motif not in MOTIFS:
        errors.append(f"design.motif must be one of: {', '.join(sorted(MOTIFS))}")
    shape = require_string(design.get("shape"), "design.shape", errors)
    if shape and shape not in SHAPES:
        errors.append(f"design.shape must be one of: {', '.join(sorted(SHAPES))}")
    palette = require_object(design.get("palette"), "design.palette", errors)
    missing_palette = PALETTE_KEYS - set(palette)
    if missing_palette:
        errors.append(f"design.palette is missing: {', '.join(sorted(missing_palette))}")
    for key in PALETTE_KEYS:
        value = require_string(palette.get(key), f"design.palette.{key}", errors)
        if value and not HEX_PATTERN.match(value):
            errors.append(f"design.palette.{key} must be a six-digit hex color")

    return errors


def build(data_path: Path, output_path: Path, template_path: Path = DEFAULT_TEMPLATE) -> None:
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ValidationError(f"Data file not found: {data_path}") from error
    except json.JSONDecodeError as error:
        raise ValidationError(f"Invalid JSON in {data_path}: {error}") from error

    errors = validate_data(data)
    if errors:
        formatted = "\n".join(f"- {error}" for error in errors)
        raise ValidationError(f"Story data validation failed:\n{formatted}")

    try:
        template = template_path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise ValidationError(f"HTML template not found: {template_path}") from error
    placeholder = "__STORY_RELATIONSHIP_DATA__"
    if template.count(placeholder) != 1:
        raise ValidationError(f"Template must contain exactly one {placeholder} placeholder")

    embedded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    embedded = embedded.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = template.replace(placeholder, embedded)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path, help="Path to the story JSON data")
    parser.add_argument("--output", type=Path, help="Destination standalone HTML file")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="Override the bundled HTML template")
    parser.add_argument("--validate-only", action="store_true", help="Validate JSON without writing HTML")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.validate_only:
            data = json.loads(args.data.read_text(encoding="utf-8"))
            errors = validate_data(data)
            if errors:
                raise ValidationError("Story data validation failed:\n" + "\n".join(f"- {error}" for error in errors))
            print(f"Valid story map data: {args.data}")
            return 0
        if args.output is None:
            raise ValidationError("--output is required unless --validate-only is used")
        build(args.data, args.output, args.template)
        print(f"Built standalone story map: {args.output}")
        return 0
    except (OSError, ValidationError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
