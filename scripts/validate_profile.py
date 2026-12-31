#!/usr/bin/env python3
"""validate_profile.py - validate LMC84 camera profile XML files.

Public API:
    validate_profile(path) -> {"pass": bool, "errors": [...], "warnings": [...]}
    validate_profile_text(text) -> same shape as validate_profile
    find_new_violations(source_text, output_text) -> list of violation dicts
    validate_source(name_or_path, registry=None, kind_override=None) -> {
        "pass": bool, "errors": [...], "warnings": [...], "unknown_keys": [...]}

A profile XML is expected to have a <map> root containing <string name="..">..</string> entries.

Checks:
  * unknown key          -> ERROR   (WARNING for candidate/lmc84 sources)
  * wrong type           -> ERROR   (non-numeric where schema says number)
  * out of range         -> ERROR   (vs configs/keys_schema.json min/max)
  * missing required key -> ERROR   (required = key present in LXX521_TEX.xml)

For candidate sources (kind "lmc84", role "candidate") unknown keys are
downgraded to WARNINGS and appended to configs/keys_unknown.txt (sorted, deduped).
"""
import json
import os
import re
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(REPO_ROOT, "configs")
KEYS_PATH = os.path.join(CONFIG_DIR, "keys.txt")
SCHEMA_PATH = os.path.join(CONFIG_DIR, "keys_schema.json")
TEX_PATH = os.path.join(CONFIG_DIR, "xml", "LXX521_TEX.xml")
UNKNOWN_PATH = os.path.join(CONFIG_DIR, "keys_unknown.txt")

_STRING_RE = re.compile(r'<string\s+name="([^"]+)"\s*>(.*?)</string>', re.S)


def _load_keys():
    with open(KEYS_PATH, encoding="utf-8") as handle:
        return {line.strip() for line in handle if line.strip()}


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _load_tex_keys():
    """Required keys = every key present in the canonical TEX baseline."""
    root = ET.parse(TEX_PATH).getroot()
    return {el.get("name") for el in root.findall("string") if el.get("name")}


def _parse_profile_text(text):
    root = ET.fromstring(text)
    if root.tag != "map":
        raise ValueError(f"root is <{root.tag}>, expected <map>")
    kv = {}
    for el in root.findall("string"):
        name = el.get("name")
        if name:
            kv[name] = el.text
    return kv


def parse_profile(path):
    """Parse a profile XML into {key: value}. Raises on malformed XML."""
    root = ET.parse(path).getroot()
    if root.tag != "map":
        raise ValueError(f"root is <{root.tag}>, expected <map>")
    kv = {}
    for el in root.findall("string"):
        name = el.get("name")
        if name:
            kv[name] = el.text
    return kv


def _is_number(value):
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _evaluate_profile(kv, keys, schema, tex_keys, unknown_is_error=True):
    """Evaluate a parsed profile.

    Returns (errors, warnings, unknown_keys, violations). Each violation is a
    dict ``{"key", "kind", "message"}`` where ``kind`` is one of ``unknown``,
    ``missing``, ``wrong_type`` or ``out_of_range``.
    """
    errors = []
    warnings = []
    unknown_keys = []
    violations = []

    def add(kind, key, message, is_error=True):
        if is_error:
            errors.append(message)
        else:
            warnings.append(message)
        violations.append({"key": key, "kind": kind, "message": message})

    # Unknown keys
    for name in kv:
        if name not in keys:
            unknown_keys.append(name)
            if unknown_is_error:
                add("unknown", name, f"unknown key: {name}")
            else:
                add("unknown", name, f"unknown key (candidate): {name}", False)

    # Missing required keys (required == present in TEX baseline)
    for name in sorted(tex_keys):
        if name not in kv:
            add("missing", name, f"missing required key: {name}")

    # Type / range checks
    for name, value in kv.items():
        spec = schema.get(name)
        if not spec:
            continue
        if spec.get("type") == "number":
            if not _is_number(value):
                add(
                    "wrong_type",
                    name,
                    f"wrong type for {name}: expected number, got {value!r}",
                )
                continue
            num = float(value)
            mn = spec.get("min")
            mx = spec.get("max")
            if mn is not None and num < mn:
                add("out_of_range", name, f"out of range {name}: {num} < {mn}")
            if mx is not None and num > mx:
                add("out_of_range", name, f"out of range {name}: {num} > {mx}")

    return errors, warnings, unknown_keys, violations


def _evaluate_text(text, keys, schema, tex_keys, unknown_is_error=True):
    try:
        kv = _parse_profile_text(text)
    except Exception as exc:
        message = f"parse error: {exc}"
        violation = {"key": None, "kind": "parse_error", "message": message}
        return [message], [], [], [violation]
    return _evaluate_profile(kv, keys, schema, tex_keys, unknown_is_error=unknown_is_error)


def _check(path, keys, schema, tex_keys, unknown_is_error=True):
    """Core check. Returns (errors, warnings, unknown_keys)."""
    try:
        kv = parse_profile(path)
    except Exception as exc:
        return [f"parse error: {exc}"], [], []
    errors, warnings, unknown_keys, _violations = _evaluate_profile(
        kv, keys, schema, tex_keys, unknown_is_error=unknown_is_error
    )
    return errors, warnings, unknown_keys


def validate_profile(path):
    """Validate a single profile file against the canonical schema (strict)."""
    keys = _load_keys()
    schema = _load_schema()
    tex_keys = _load_tex_keys()
    errors, warnings, _unknown = _check(path, keys, schema, tex_keys, unknown_is_error=True)
    return {"pass": len(errors) == 0, "errors": errors, "warnings": warnings}


def validate_profile_text(text):
    """Validate profile XML text against the canonical schema (strict)."""
    keys = _load_keys()
    schema = _load_schema()
    tex_keys = _load_tex_keys()
    errors, warnings, _unknown, _violations = _evaluate_text(
        text, keys, schema, tex_keys, unknown_is_error=True
    )
    return {"pass": len(errors) == 0, "errors": errors, "warnings": warnings}


def find_new_violations(source_text, output_text):
    """Return output violations not already present in source.

    Violations are compared by ``(kind, key)`` signature so pre-existing
    baseline problems in the source/TEX profile do not gate new output, while
    a newly invalid key, wrong type, missing key or unknown key does.
    """
    keys = _load_keys()
    schema = _load_schema()
    tex_keys = _load_tex_keys()
    _src_errors, _src_warnings, _src_unknown, source_violations = _evaluate_text(
        source_text, keys, schema, tex_keys, unknown_is_error=True
    )
    _out_errors, _out_warnings, _out_unknown, output_violations = _evaluate_text(
        output_text, keys, schema, tex_keys, unknown_is_error=True
    )
    baseline = {(item["kind"], item["key"]) for item in source_violations}
    return [
        item
        for item in output_violations
        if (item["kind"], item["key"]) not in baseline
    ]


def _append_unknown_keys(unknown_keys):
    """Append unknown keys to configs/keys_unknown.txt, sorted and deduped."""
    existing = set()
    if os.path.isfile(UNKNOWN_PATH):
        with open(UNKNOWN_PATH, encoding="utf-8") as handle:
            existing = {line.strip() for line in handle if line.strip()}
    existing.update(unknown_keys)
    with open(UNKNOWN_PATH, "w", encoding="utf-8") as handle:
        for name in sorted(existing):
            handle.write(name + "\n")


def _resolve(name_or_path, registry, kind_override):
    """Resolve a source name or path to (path, kind, role)."""
    # Direct filesystem path
    if name_or_path and (os.path.isabs(name_or_path) or os.path.exists(name_or_path)):
        path = name_or_path if os.path.isabs(name_or_path) else os.path.join(REPO_ROOT, name_or_path)
        kind = kind_override or "lmc84"
        role = "candidate" if "/candidates/" in path.replace("\\", "/") else "canonical"
        return path, kind, role

    if registry is None:
        registry_path = os.path.join(CONFIG_DIR, "sources.json")
        with open(registry_path, encoding="utf-8") as handle:
            registry = json.load(handle)

    for entry in registry.get("sources", []):
        if entry.get("name") == name_or_path:
            path = entry["path"]
            if not os.path.isabs(path):
                path = os.path.join(REPO_ROOT, path)
            kind = kind_override or entry.get("kind", "lmc84")
            role = entry.get("role", "candidate")
            return path, kind, role

    raise ValueError(f"unknown source: {name_or_path}")


def _is_candidate_source(kind, role):
    return kind == "lmc84" and role == "candidate"


def validate_source(name_or_path, registry=None, kind_override=None):
    """Validate a registered source or direct path.

    For candidate sources (kind=lmc84, role=candidate) unknown keys are
    WARNINGS (not ERRORS) and are appended to configs/keys_unknown.txt.
    """
    path, kind, role = _resolve(name_or_path, registry, kind_override)
    keys = _load_keys()
    schema = _load_schema()
    tex_keys = _load_tex_keys()
    candidate = _is_candidate_source(kind, role)
    errors, warnings, unknown_keys = _check(path, keys, schema, tex_keys, unknown_is_error=not candidate)

    if candidate and unknown_keys:
        _append_unknown_keys(unknown_keys)

    return {
        "pass": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "unknown_keys": sorted(unknown_keys),
    }
