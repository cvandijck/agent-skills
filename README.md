# agent-skills

Christophe's personal agent skills, kept in one place and installed in every project as [Claude Code plugins](https://code.claude.com/docs/en/plugins/install.md). [APM](https://microsoft.github.io/apm/) generates the plugin and marketplace manifests from the `apm.yml` files.

| Plugin | Skills |
| --- | --- |
| `way-of-working` | `/way-of-working:next` picks the session's work, `/way-of-working:auto-review` reviews a pull request, `/way-of-working:wrap-up` records what a session settled |

The `way-of-working` skills work with the labels, documents and release steps of projects made from [cookiecutter-python](https://github.com/cvandijck/cookiecutter-python). In other repositories they use what is there.

## Install

On a computer, once for all projects:

```console
claude plugin marketplace add cvandijck/agent-skills
claude plugin install way-of-working@cvandijck
```

Then turn on auto-update: `/plugin` → **Marketplaces** → `cvandijck`.

For cloud sessions, once per claude.ai account:

1. Open [Customize > Plugins](https://claude.ai/customize/plugins) and choose **Add > Add marketplace**.
2. Enter `cvandijck/agent-skills`, then add `way-of-working` from it.
3. Turn on **Sync automatically** for the marketplace.

## Change a skill

1. Edit it under `plugins/<plugin>/skills/`.
2. Raise `version` in `plugins/<plugin>/apm.yml`: patch for a fix, minor for a new or changed skill, major when a skill is removed or renamed. Without a new version, installed copies never update.
3. Run `make pack` and commit the manifests it generates. Never edit those by hand.
4. Open a pull request. CI checks the manifests and the version. Merging it to `main` is the release.

To try a change before merging: `claude --plugin-dir plugins/<plugin>`.

## Add a plugin

Create `plugins/<name>/apm.yml` (copy `plugins/way-of-working/apm.yml`) and `plugins/<name>/skills/<skill>/SKILL.md`, list the plugin under `packages` in the root `apm.yml`, add it to the table above, and run `make pack`. Each plugin has its own version and is installed separately, so a project only gets the ones it needs.

`make help` lists the targets. They need [uv](https://docs.astral.sh/uv/), which runs the pinned APM version.
