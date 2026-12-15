"""Keep shipped template references coherent without overwriting live components."""

import hashlib
import json
from pathlib import Path

import frappe


def sync_template_components():
	from shop.themes import descendant_ids, stale_components

	root = Path(frappe.get_app_path("shop", "builder_templates"))
	for group in sorted(root.iterdir()):
		if not group.is_dir() or group.name.startswith((".", "_")):
			continue
		fixtures = {}
		mapping = {}
		for path in sorted((group / "components").glob("*/*.json")):
			fixture = json.loads(path.read_text())
			name = fixture["name"]
			block = frappe.parse_json(fixture["block"])
			fixtures[name] = (fixture, block)
			current = frappe.db.get_value("Builder Component", name, "block")
			if current and descendant_ids(frappe.parse_json(current)) != descendant_ids(block):
				# Existing live pages may still reference the old block IDs. Keep them intact.
				mapping[name] = component_version_name(name, block)
		if not mapping:
			continue
		for original, name in mapping.items():
			if frappe.db.exists("Builder Component", name):
				continue
			fixture, block = fixtures[original]
			doc = frappe.get_doc(
				{
					"doctype": "Builder Component",
					"name": name,
					"component_name": fixture.get("component_name") or original,
					"block": frappe.as_json(rewrite_references(block, mapping)),
				}
			)
			doc.insert(ignore_permissions=True, set_name=name)
		for path in sorted((group / "pages").glob("*/*.json")):
			fixture = json.loads(path.read_text())
			name = fixture["name"]
			if not frappe.db.exists(
				"Builder Page", {"name": name, "is_template": 1, "template_group": group.name}
			):
				continue
			blocks = rewrite_references(frappe.parse_json(fixture["blocks"]), mapping)
			if stale_components(blocks):
				frappe.throw(f"Shipped template {name} still has incompatible components")
			frappe.db.set_value("Builder Page", name, "blocks", frappe.as_json(blocks), update_modified=False)
	frappe.clear_cache(doctype="Builder Component")


def rewrite_references(value, mapping):
	if isinstance(value, list):
		return [rewrite_references(item, mapping) for item in value]
	if isinstance(value, dict):
		return {
			key: mapping.get(item, item)
			if key in ("extendedFromComponent", "isChildOfComponent")
			else rewrite_references(item, mapping)
			for key, item in value.items()
		}
	return value


def component_version_name(name, block):
	digest = hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest()[:12]
	return f"{name}-{digest}"
