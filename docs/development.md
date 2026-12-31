# Development

Each skill has an `apm.yml` with its version, authors, and license. When you change
what a skill does, raise the `version` there and in `.claude-plugin/marketplace.json`
in the same pull request: the major version if people have to change how they use the
skill, the minor version for new or changed behavior, and the patch version for a
clarification.

Merging a new version to `main` releases it. The
[tag-skills](../.github/workflows/tag-skills.yml) workflow creates the tag that APM looks
for, `<skill>--v<version>`, so do not create these tags by hand. Do not tag the
repository as a whole either (`v0.1.0` or `0.1.0`), because APM would take that for a
version of every skill. A tag is never moved, so if another pull request has released
your version in the meantime, raise it again before you merge. Otherwise people who
install by version do not get your change.

Every pull request runs these checks, which you can run yourself with
[tox](https://tox.wiki/) and Python 3.12:

```bash
tox -e apm,security-static,security-deps
```

- `apm` checks each `apm.yml`, and that APM can install the skills.
- `security-static` runs
  [Cisco's skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) on what is
  committed, for prompt injection, data exfiltration, and unsafe commands. It also stops
  at every new or changed network request in a script. Review the request, then list it in
  [ci/check_scan.py](../ci/check_scan.py).
- `security-deps` looks for known vulnerabilities in the packages that the checks install.

`tox -e security-llm` has Claude review each skill for security problems, read-only, with
the [script](https://github.com/con/skills/blob/master/ci/security_review.py) and
[prompt](https://github.com/con/skills/blob/master/skills/skill-security-review/SKILL.md)
of con/skills, at the commit that [tox.ini](../tox.ini) names. It needs Claude Code and
`ANTHROPIC_API_KEY`, so CI does not run it. For a change from outside the project, run it
from a checkout of `main` on the skill in the pull request's checkout, so that the change
cannot alter the review or read the key:
`tox -e security-llm -- /path/to/pr/dandiset-metadata`.
