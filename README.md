# agent-skills

Christophe's personal agent skills, kept in one place and installed in every project as [Claude Code plugins](https://code.claude.com/docs/en/plugins/install.md). [Hermes Agent](https://github.com/NousResearch/hermes-agent) installs them too, as [Agent Plugins](https://agent-plugins.org). [APM](https://microsoft.github.io/apm/) generates the plugin and marketplace manifests from the `apm.yml` files. APM can't express dependencies between Claude plugins or their display names, so those are in `claude-extras.json`, which `make pack` adds to the manifests.

| Plugin | Skills |
| --- | --- |
| `way-of-working` | `/way-of-working:plan` takes a new app or a large new part from idea to issues, with a clickable mock when it has a UI, `/way-of-working:next` picks the session's work, `/way-of-working:pr-description` writes a pull request's description as an overview of what changed, `/way-of-working:auto-review` reviews a pull request, `/way-of-working:wrap-up` records what a session settled |
| `general` | `/general:improve-skill` changes a skill of any plugin here, from within any project, and opens the pull request |
| `branding` | `/branding:logo` designs a logo and draws its icon files from a script, `/branding:splash-animation` animates it for a loading screen, `/branding:button-icons` chooses or draws the icons on buttons, and brings a ready set in outline and solid, `/branding:promo-video` makes promo videos of a web app from scripted recordings, and keeps their storyboards in the project's docs |
| `trame` | `/trame:trame` explains how trame works, `/trame:build-app` starts a trame app from a template and says where its parts go |
| `vtk` | `/vtk:vtk` covers VTK from Python: NumPy arrays, rendering, and looking up the API |

The `way-of-working` skills work with the labels, documents and release steps of projects made from [cookiecutter-python](https://github.com/cvandijck/cookiecutter-python). In other repositories they use what is there.

`way-of-working` requires Matt Pocock's [`mattpocock-skills`](https://github.com/mattpocock/skills) plugin, whose `grilling` and `domain-modeling` skills the workflow uses to plan work and refine issues. Without it, `way-of-working` does not load.

Every other plugin requires `general`, so that a skill can be improved from wherever it is used.

## Install

On a computer, once for all projects:

```console
claude plugin marketplace add cvandijck/agent-skills
claude plugin install way-of-working@cvandijck
claude plugin install branding@cvandijck
claude plugin install trame@cvandijck
claude plugin install vtk@cvandijck
```

`trame` and `vtk` are of use only in projects with trame or VTK: add `--scope project` to install them in one project.

Each of them also installs `general`. `way-of-working` also installs `mattpocock-skills` from Anthropic's official marketplace. If Claude Code reports that marketplace as missing, run `claude plugin marketplace add anthropics/claude-plugins-official` and install again.

Then turn on auto-update: `/plugin` → **Marketplaces** → `cvandijck`.

For cloud sessions, once per claude.ai account:

1. Open [Customize > Plugins](https://claude.ai/customize/plugins) and add `mattpocock-skills` from **Discover**. It is not added automatically here.
2. Choose **Add > Add marketplace**, enter `cvandijck/agent-skills`, then add `general` and the other plugins you want from it. Unlike on a computer, `general` is not added automatically here, and without it the others do not load.
3. Turn on **Sync automatically** for the marketplace.

## Install in Hermes

Install each plugin you want from its folder:

```console
hermes plugins install cvandijck/agent-skills/plugins/general --enable
hermes plugins install cvandijck/agent-skills/plugins/vtk --enable
```

Hermes reads each folder's `plugin.json`, which has no dependencies: add `general` yourself, and for `way-of-working` the `grilling` and `domain-modeling` skills of `mattpocock-skills`. The skills are written for Claude Code, so a step that relies on it may not work in Hermes.

## Change a skill

From any project, type `/general:improve-skill` with what should change, such as `/general:improve-skill next: leave out Dependabot pull requests`. It follows these steps, which also work by hand:

1. Edit it under `plugins/<plugin>/skills/`.
2. Raise `version` in `plugins/<plugin>/apm.yml`: patch for a fix, minor for a new or changed skill, major when a skill is removed or renamed. Without a new version, installed copies never update.
3. Run `make pack` and commit the manifests it generates. Never edit those by hand.
4. Open a pull request. CI checks the manifests and the version. Merging it to `main` is the release.

To try a change before merging: `claude --plugin-dir plugins/<plugin>`.

## Add a plugin

Create `plugins/<name>/apm.yml` (copy `plugins/way-of-working/apm.yml`) and `plugins/<name>/skills/<skill>/SKILL.md`, list the plugin under `packages` in the root `apm.yml`, give it the dependency on `general` in `claude-extras.json`, add it to the table above, and run `make pack`. Each plugin has its own version and is installed separately, so a project only gets the ones it needs.

`make help` lists the targets. They need [uv](https://docs.astral.sh/uv/), which runs the pinned APM version.
