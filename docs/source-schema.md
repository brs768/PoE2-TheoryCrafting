 # ExileData source mapping

References: https://docs.exiledata.dev/downloads and https://docs.exiledata.dev/file-map

- skill_gems.grants_skills -> skills keys; retain exact gem paths.
- skills.active_skill.description and stat_sets contain descriptions and rendered stats.
- support_gem.allowed_types and active skill types are inputs to compatibility analysis, not sufficient proof.
- passive_skill_trees/Default.json contains nested passives; join ascendancy IDs to ascendancies. A dedicated importer is still needed.
- uniques and unique_details lack reliable item-to-modifier associations; use another verified source.
- mods.text and keywords provide useful search material.

Run `python import_exiledata.py --patch PATCH` with a real published numeric patch. The adapter requires the documented patch response header. Manifest checksum comparison and live schema validation remain pending. The raw tables include non-player records; search hits require filtering before build recommendations.

Live download was unavailable in the development environment; no real data imported yet.
