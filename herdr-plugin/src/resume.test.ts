import { execFileSync } from "node:child_process";
import { describe, expect, it } from "vitest";
import type { HcTerminal } from "./fork";
import { type ResumeDeps, resume, resumeCommand } from "./resume";

const ENVIRONMENTS = [{ name: "Local" }, { name: "Box", host: "box", vault: "/r/vault" }];

const lost: HcTerminal = {
	address: "t85",
	name: "rv-25131",
	cwd: "/v/agents/gx_reviews",
	foreground: { name: "zsh", argv: ["/bin/zsh", "-l"], cwd: "/v/agents/gx_reviews" },
	status: null,
	labels: { "gb.harness": "claude", "gb.session": "aaaa-1111", "gb.transcript": "/h/x/aaaa-1111.jsonl", "gb.flags": "--model opus --effort high" },
};

describe("resumeCommand", () => {
	it("runs resume_agent.sh in the session's directory with its flags", () => {
		expect(resumeCommand(lost, "/v", ENVIRONMENTS)).toBe(
			"cd /v/agents/gx_reviews && sh /v/agents/_shared/scripts/resume_agent.sh claude aaaa-1111 /h/x/aaaa-1111.jsonl --model opus --effort high",
		);
	});

	it("resumes a terminal labelled before gb.flags", () => {
		const { "gb.flags": _, ...labels } = lost.labels!;
		expect(resumeCommand({ ...lost, labels }, "/v", ENVIRONMENTS)).toMatch(/aaaa-1111\.jsonl$/);
	});

	it("uses the remote machine's own vault", () => {
		expect(resumeCommand({ ...lost, address: "box/t1" }, "/v", ENVIRONMENTS)).toContain("sh /r/vault/agents/_shared/scripts/resume_agent.sh");
		expect(() => resumeCommand({ ...lost, address: "other/t1" }, "/v", ENVIRONMENTS)).toThrow(/other has no vault/);
	});

	it("quotes what a shell would split or expand", () => {
		const labels = { ...lost.labels, "gb.harness": "codex", "gb.transcript": "/h/it's $HOME", "gb.flags": '-c model_reasoning_effort="high"' };
		const command = resumeCommand({ ...lost, cwd: "/", labels }, "/v", ENVIRONMENTS).replace("sh /v/agents/_shared/scripts/resume_agent.sh", "printf '%s\\n'");
		expect(execFileSync("sh", ["-c", command], { encoding: "utf8" })).toBe(`codex\naaaa-1111\n/h/it's $HOME\n-c\nmodel_reasoning_effort="high"\n`);
	});

	it("refuses a terminal that isn't at a shell, or has no known session", () => {
		expect(() => resumeCommand({ ...lost, foreground: { name: "claude" } }, "/v", ENVIRONMENTS)).toThrow(/running claude/);
		expect(() => resumeCommand({ ...lost, foreground: null }, "/v", ENVIRONMENTS)).toThrow(/not a shell/);
		expect(() => resumeCommand({ ...lost, labels: {} }, "/v", ENVIRONMENTS)).toThrow(/no session/);
		expect(() => resumeCommand({ ...lost, labels: { ...lost.labels, "gb.harness": "cursor" } }, "/v", ENVIRONMENTS)).toThrow(/harness/);
	});
});

describe("resume", () => {
	function deps(source: HcTerminal, transcript = true) {
		const runs: string[][] = [];
		const queries: string[][] = [];
		const d: ResumeDeps = {
			query: (argv) => {
				queries.push(argv);
				return argv[1] === "get" ? { status: 0, stdout: JSON.stringify(source), stderr: "" } : { status: transcript ? 0 : 1, stdout: "", stderr: "" };
			},
			run: (argv) => {
				runs.push(argv);
				return { status: 0, stdout: "{}", stderr: "" };
			},
			vaultRoot: "/v",
			environments: ENVIRONMENTS,
		};
		return { d, runs, queries };
	}

	it("types the command into the terminal, once its transcript is found on its machine", () => {
		const source = { ...lost, address: "box/t1" };
		const { d, runs, queries } = deps(source);
		expect(resume(d, "box/t1")).toEqual({ message: "Resumed rv-25131" });
		expect(queries).toContainEqual(["hc", "exec", "--on", "box", "test", "-f", "/h/x/aaaa-1111.jsonl"]);
		expect(runs).toEqual([["hc", "send", "--json", "box/t1", resumeCommand(source, "/v", ENVIRONMENTS)]]);
	});

	it("types nothing without the transcript", () => {
		const { d, runs } = deps(lost, false);
		expect(() => resume(d, "t85")).toThrow(/transcript/);
		expect(runs).toEqual([]);
	});

	it("reports hc send's failure", () => {
		const { d } = deps(lost);
		d.run = () => ({ status: 1, stdout: "", stderr: "a person is typing" });
		expect(() => resume(d, "t85")).toThrow("a person is typing");
	});
});
