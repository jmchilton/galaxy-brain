import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { loadLaunchers, loadProfiles, loadRecords, recordFiles, vaultFiles } from "./vault";

const VAULT = fileURLToPath(new URL("../../vault", import.meta.url));

describe("vault", () => {
	it("lists repository files with vault-relative paths and times", () => {
		const files = vaultFiles(VAULT);
		const launchers = files.find((f) => f.path === "repositories/galaxy/reviews/LAUNCHERS.md");
		expect(launchers?.mtime).toBeGreaterThan(0);
		expect(launchers?.ctime).toBeGreaterThan(0);
		expect(files.every((f) => f.path.startsWith("repositories/"))).toBe(true);
	});

	it("loads repo launchers before _defaults ones", () => {
		const launchers = loadLaunchers(VAULT);
		expect(launchers.find((l) => l.repo === "galaxy" && l.kind === "reviews" && l.label === "⚡ Quick merge")).toBeDefined();
		const firstDefault = launchers.findIndex((l) => l.repo === null);
		expect(firstDefault === -1 || launchers.slice(firstDefault).every((l) => l.repo === null)).toBe(true);
	});

	it("skips command launchers, which only Obsidian runs", () => {
		const launchers = loadLaunchers(VAULT);
		expect(launchers.filter((l) => l.command)).toEqual([]);
		expect(launchers.find((l) => l.kind === "issues_incubator" && l.label === "💭 New session")).toBeDefined();
	});

	it("loads records across repos with titles from index.md", () => {
		const records = loadRecords(VAULT);
		expect(new Set(records.map((r) => r.repo))).toContain("galaxy");
		expect(records.some((r) => r.repo === "_defaults")).toBe(false);
		expect(records.some((r) => r.title !== r.name)).toBe(true);
	});

	it("loads the shared agent profiles", () => {
		expect(loadProfiles(VAULT).map((p) => p.name)).toContain("Sonnet (medium)");
	});
});

describe("recordFiles", () => {
	const root = mkdtempSync(join(tmpdir(), "gb-vault-"));
	const files = [
		"repositories/_defaults/branches/LAUNCHERS.md",
		"repositories/_defaults/branches/active/x/index.md",
		"repositories/galaxy/branches/LAUNCHERS.md",
		"repositories/galaxy/branches/active/a/index.md",
		"repositories/galaxy/branches/active/a/subagents/one.md",
		"repositories/galaxy/branches/active/ab/index.md",
		"repositories/galaxy/branches/merged/b/index.md",
		"repositories/galaxy/reviews/LAUNCHERS.md",
		"outside/branches/active/a/index.md",
	];
	for (const path of files) {
		mkdirSync(dirname(join(root, path)), { recursive: true });
		writeFileSync(join(root, path), "# T\n");
	}
	const paths = (...refs: string[]) => recordFiles(root, refs).map((file) => file.path).sort();

	it("lists only the named records' files, in any status, and their kinds' launchers", () => {
		expect(paths("galaxy/branches/a", "galaxy/branches/b", "galaxy/branches/a")).toEqual([
			"repositories/_defaults/branches/LAUNCHERS.md",
			"repositories/galaxy/branches/LAUNCHERS.md",
			"repositories/galaxy/branches/active/a/index.md",
			"repositories/galaxy/branches/active/a/subagents/one.md",
			"repositories/galaxy/branches/merged/b/index.md",
		]);
	});

	it("finds nothing for malformed refs, unknown repositories and kinds, and _defaults", () => {
		expect(paths("", "galaxy", "galaxy/branches", "galaxy/branches/active/a", "../outside/branches/a", "../branches/a", "galaxy/../a", "nope/branches/a", "galaxy/nope/a", "_defaults/branches/x")).toEqual([]);
	});
});
