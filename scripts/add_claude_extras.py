"""Add the fields of claude-extras.json to the manifests that `apm pack` generated.

APM has no field for a Claude plugin that depends on another plugin, for the marketplaces such a
dependency may come from, or for the name that Claude shows for a plugin.
"""

import json
from pathlib import Path


def add_fields(manifest_path: Path, fields: dict) -> None:
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest.update(fields)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def add_display_names(marketplace_path: Path, plugins: dict) -> None:
    """Name the plugins in the marketplace too, which is what Claude reads before one is installed."""
    marketplace = json.loads(marketplace_path.read_text(encoding='utf-8'))
    for entry in marketplace['plugins']:
        if display_name := plugins.get(entry['name'], {}).get('displayName'):
            entry['displayName'] = display_name
    add_fields(marketplace_path, {'plugins': marketplace['plugins']})


def main() -> None:
    extras = json.loads(Path('claude-extras.json').read_text(encoding='utf-8'))
    add_fields(Path('.claude-plugin/marketplace.json'), extras['marketplace'])
    add_display_names(Path('.claude-plugin/marketplace.json'), extras['plugins'])
    for plugin, fields in extras['plugins'].items():
        add_fields(Path('plugins', plugin, '.claude-plugin/plugin.json'), fields)


if __name__ == '__main__':
    main()
