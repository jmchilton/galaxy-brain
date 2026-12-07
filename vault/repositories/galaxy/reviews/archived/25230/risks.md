Risks are minimal - this change swaps the `docker images` output format used by the mulled resolver's cached-image listing and adds a new parsing helper in `docker_util`; it doesn't lock Galaxy into difficult-to-change choices (a two-way door).

<details><summary>Risk Review Advice</summary>

Reviewers should confirm the Go template `{{.Repository}}:{{.Tag}}` yields identical identifiers to the old JSON path on Docker (e.g. images with a registry port in the repository name, digest-only images reported as `repo:<none>` - the old code dropped empty tags but kept `<none>` tags too, while the new code only drops lines starting with `<none>`). Also note `container_classes.py` (`build_docker_images_command(truncate=False, format="json", ...)` around line 584) still uses the `json` format, so Podman behavior there remains as before.

</details>
