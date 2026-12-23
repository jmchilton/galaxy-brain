// Vault reads from disk: the Node counterpart of the Obsidian plugin's app.vault calls.

import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { basename, dirname, join, relative } from "node:path";
import { parse } from "yaml";
import { type Launcher, launcherScope, parseLaunchers, withSections } from "../../obsidian-plugin/src/launchers";
import { type Environment, LOCAL_ENVIRONMENT, parseEnvironments } from "../../obsidian-plugin/src/environments";
import { FALLBACK_PROFILES, type Profile, parseProfiles } from "../../obsidian-plugin/src/profiles";
import { collectRecords, type RecordSummary, type VaultFile } from "../../obsidian-plugin/src/repository";
import { DEFAULTS_REPO, isTerminalStatus, RECORD_KINDS } from "../../site/src/lib/records";

const PROFILES_PATH = "agents/_shared/AGENT_PROFILES.yml";
const ENVIRONMENTS_PATH = "agents/_shared/ENVIRONMENTS.yml";

/** Replaces the file in one step, so Obsidian and sync never see half of it. */
export function writeAtomic(path: string, data: string) {
	mkdirSync(dirname(path), { recursive: true });
	const tmp = join(dirname(path), `.${basename(path)}.${process.pid}.tmp`);
	writeFileSync(tmp, data);
	renameSync(tmp, path);
}

/** Sorted names of a directory's subdirectories, or of its files; none when it doesn't exist. */
export const childNames = (dir: string, directories: boolean) =>
	existsSync(dir) ? readdirSync(dir, { withFileTypes: true }).filter((entry) => entry.isDirectory() === directories).map((entry) => entry.name).sort() : [];

/** Markdown files under a vault-relative directory, with vault-relative paths. */
function markdownFiles(vaultRoot: string, root: string): VaultFile[] {
	const files: VaultFile[] = [];
	const walk = (dir: string) => {
		for (const entry of readdirSync(dir, { withFileTypes: true })) {
			const path = join(dir, entry.name);
			if (entry.isDirectory()) walk(path);
			else if (entry.name.endsWith(".md")) files.push(vaultFile(vaultRoot, path));
		}
	};
	walk(join(vaultRoot, root));
	return files;
}

function vaultFile(vaultRoot: string, path: string): VaultFile {
	const stat = statSync(path);
	return { path: relative(vaultRoot, path), mtime: stat.mtimeMs, ctime: stat.birthtimeMs };
}

/** Markdown files under `repositories/`, with vault-relative paths. */
export const vaultFiles = (vaultRoot: string): VaultFile[] => markdownFiles(vaultRoot, "repositories");

/** The part of {@link vaultFiles} that `<repo>/<kind>/<name>` records need: their own files, in any status, and their kinds' launchers. */
export function recordFiles(vaultRoot: string, refs: string[]): VaultFile[] {
	const root = join(vaultRoot, "repositories");
	const repos = childNames(root, true).filter((repo) => repo !== DEFAULTS_REPO);
	const dirs = new Set<string>();
	const launchers = new Set<string>();
	for (const ref of refs) {
		const [repo = "", kind = "", name = "", ...rest] = ref.split("/");
		// Matched against listings, so a ref can't leave repositories/.
		if (rest.length || !repos.includes(repo) || !(RECORD_KINDS as readonly string[]).includes(kind)) continue;
		const statuses = childNames(join(root, repo, kind), true).filter((status) => childNames(join(root, repo, kind, status), true).includes(name));
		if (!statuses.length) continue;
		for (const status of statuses) dirs.add(`repositories/${repo}/${kind}/${status}/${name}`);
		for (const owner of [repo, DEFAULTS_REPO]) launchers.add(join(root, owner, kind, "LAUNCHERS.md"));
	}
	return [...[...launchers].filter((path) => existsSync(path)).map((path) => vaultFile(vaultRoot, path)), ...[...dirs].flatMap((dir) => markdownFiles(vaultRoot, dir))];
}

export const readVault = (vaultRoot: string, path: string): string => {
	const full = join(vaultRoot, path);
	return existsSync(full) ? readFileSync(full, "utf8") : "";
};

export function loadLaunchers(vaultRoot: string, files = vaultFiles(vaultRoot)): Launcher[] {
	// Repo files sort before `_defaults`, so a repo's own launchers list first. Command launchers are Obsidian-only.
	return files
		.flatMap((file) => {
			const scope = launcherScope(file.path);
			return scope ? [{ file, scope }] : [];
		})
		.sort((a, b) => Number(a.scope.repo === null) - Number(b.scope.repo === null))
		.flatMap(({ file, scope }) => parseLaunchers(readVault(vaultRoot, file.path), scope))
		.filter((launcher) => !launcher.command);
}

/** Records with their queue sections, so section-scoped launchers match. */
export function loadRecords(vaultRoot: string, files = vaultFiles(vaultRoot)): RecordSummary[] {
	const read = (path: string) => readVault(vaultRoot, path);
	return withSections(collectRecords(files, undefined, read), (path) => (existsSync(join(vaultRoot, path)) ? read(path) : undefined));
}

/** Open records first, then newest first. */
export const byRecent = (a: RecordSummary, b: RecordSummary) => Number(isTerminalStatus(a.status)) - Number(isTerminalStatus(b.status)) || b.mtime - a.mtime;

export function loadProfiles(vaultRoot: string): Profile[] {
	try {
		const profiles = parseProfiles(parse(readVault(vaultRoot, PROFILES_PATH)));
		if (profiles.length > 0) return profiles;
	} catch {
		// Fall through to the defaults, as Obsidian does.
	}
	return FALLBACK_PROFILES;
}

export function loadEnvironments(vaultRoot: string): Environment[] {
	try {
		const environments = parseEnvironments(parse(readVault(vaultRoot, ENVIRONMENTS_PATH)));
		if (environments.length > 0) return environments;
	} catch {
		// Fall through to this machine only, as Obsidian does.
	}
	return [LOCAL_ENVIRONMENT];
}
