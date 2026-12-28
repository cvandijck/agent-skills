"""Add the fields of claude-extras.json to the manifests that `apm pack` generated.

APM has no field for a Claude plugin that depends on another plugin, or for the marketplaces such a
dependency may come from.
"""

import json
from pathlib import Path


def add_fields(manifest_path: Path, fields: dict) -> None:
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest.update(fields)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main() -> None:
    extras = json.loads(Path('claude-extras.json').read_text(encoding='utf-8'))
    add_fields(Path('.claude-plugin/marketplace.json'), extras['marketplace'])
    for plugin, fields in extras['plugins'].items():
        add_fields(Path('plugins', plugin, '.claude-plugin/plugin.json'), fields)


if __name__ == '__main__':
    main()
