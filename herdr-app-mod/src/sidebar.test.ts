import { describe, expect, it } from "vitest";
import { CLEAN_TTL_S, canFork, canResume, cleanLabel, cleanSince, closeCleanCommand, closePageCommand, copyableName, expiredClean, groupPanes, machineIcon, pagePanes, rowText, type SidebarPane } from "./sidebar";

const CLAUDE = { key: "claude", name: "Claude Code", agent: true, shell: false };
const ZSH = { key: "shell", name: "zsh", agent: false, shell: true };

function pane(over: Partial<SidebarPane>): SidebarPane {
	return { pane: "p", terminal: "t1", cwd: "/v/agents/factory", status: "idle", title: "", program: CLAUDE, name: null, machine: null, session: null, tab: "tab1", clean: null, ...over };
}

describe("groupPanes", () => {
	it("groups agents by agent dir, alphabetically, with shells and other folders under Other last", () => {
		const groups = groupPanes([
			pane({ pane: "a", cwd: "/v/agents/gx_branches" }),
			pane({ pane: "b", program: ZSH, status: null }),
			pane({ pane: "c" }),
			pane({ pane: "d", cwd: "/Users/me/projects/galaxy" }),
			pane({ pane: "e", cwd: "/home/u/vault/agents/factory/", machine: "box" }),
			pane({ pane: "f", terminal: null }),
		]);
		expect(groups.map((g) => [g.label, g.rows.map((r) => r.pane)])).toEqual([
			["factory", ["c", "e"]],
			["gx_branches", ["a"]],
			["Other", ["b", "d"]],
		]);
	});

	it("puts desk agents first in a group without a header; a desk dir's shells stay in Other", () => {
		const groups = groupPanes([
			pane({ pane: "a" }),
			pane({ pane: "tg", cwd: "/v/agents/telegram" }),
			pane({ pane: "bridge", cwd: "/v/agents/telegram", program: ZSH, status: null }),
			pane({ pane: "duet", cwd: "/home/u/vault/agents/duet", machine: "box" }),
		]);
		expect(groups.map((g) => [g.label, g.header, g.rows.map((r) => r.pane)])).toEqual([
			["Desks", false, ["tg", "duet"]],
			["factory", true, ["a"]],
			["Other", true, ["bridge"]],
		]);
	});

	it("keeps a shell that replaced a lost agent in the agent's group", () => {
		const groups = groupPanes([
			pane({ pane: "agent" }),
			pane({ pane: "lost", program: ZSH, status: null, session: "s1" }),
			pane({ pane: "desk", cwd: "/v/agents/telegram", program: ZSH, status: null, session: "s2" }),
			pane({ pane: "shell", program: ZSH, status: null }),
		]);
		expect(groups.map((g) => [g.label, g.rows.map((r) => r.pane)])).toEqual([
			["Desks", ["desk"]],
			["factory", ["agent", "lost"]],
			["Other", ["shell"]],
		]);
	});

	it("keeps rows in pane order whatever their status", () => {
		const groups = groupPanes([
			pane({ pane: "idle", status: "idle" }),
			pane({ pane: "none", status: null }),
			pane({ pane: "working", status: "working" }),
			pane({ pane: "blocked", status: "blocked" }),
			pane({ pane: "done", status: "done" }),
			pane({ pane: "working2", status: "working" }),
		]);
		expect(groups[0]!.rows.map((r) => r.pane)).toEqual(["idle", "none", "working", "blocked", "done", "working2"]);
	});
});

describe("pagePanes", () => {
	const tabs = [{ id: "t1", name: "📓 galaxy/reviews/7" }, { id: "t2", name: "🧠 Agents" }, { id: "t3", name: "shell" }];

	it("lists mod panes by their tab's name, sorted", () => {
		const pages = pagePanes(
			[
				{ pane: "a", terminal: null, mod: "gb-record", tab: "t1" },
				{ pane: "b", terminal: null, mod: "gb-board", tab: "t2" },
				{ pane: "c", terminal: "t9", tab: "t3" },
				{ pane: "d", terminal: null, mod: "files", tab: "t3" },
			],
			tabs,
		);
		expect(pages).toEqual([
			{ pane: "a", tab: "t1", name: "📓 galaxy/reviews/7", status: null },
			{ pane: "b", tab: "t2", name: "🧠 Agents", status: null },
		]);
	});

	it("falls back to the mod's name without a named tab", () => {
		expect(pagePanes([{ pane: "a", terminal: null, mod: "gb-board", tab: "gone" }], tabs)[0]!.name).toBe("gb-board");
	});
});

describe("cleanLabel", () => {
	it("is the gb.clean label's epoch seconds", () => {
		expect(cleanLabel({ "gb.clean": "1798037547", "gb.session": "s" })).toBe(1798037547);
	});

	it("is null when absent or not a time", () => {
		expect(cleanLabel(undefined)).toBeNull();
		expect(cleanLabel({})).toBeNull();
		expect(cleanLabel({ "gb.clean": "" })).toBeNull();
		expect(cleanLabel({ "gb.clean": "soon" })).toBeNull();
		expect(cleanLabel({ "gb.clean": "-5" })).toBeNull();
	});
});

describe("cleanSince", () => {
	it("is the clean finish's time once the agent settles", () => {
		for (const status of ["done", "idle", null]) expect(cleanSince(pane({ status, clean: 100 }))).toBe(100);
	});

	it("is null while the agent works or needs a person, or without the label", () => {
		for (const status of ["working", "blocked", "error"]) expect(cleanSince(pane({ status, clean: 100 }))).toBeNull();
		expect(cleanSince(pane({ status: "done" }))).toBeNull();
	});
});

describe("expiredClean", () => {
	it("is the clean rows at least four hours old", () => {
		const now = 100 + CLEAN_TTL_S;
		const rows = [pane({ pane: "old", status: "done", clean: 100 }), pane({ pane: "young", status: "done", clean: 101 }), pane({ pane: "busy", status: "working", clean: 1 }), pane({ pane: "plain", status: "done" })];
		expect(CLEAN_TTL_S).toBe(4 * 60 * 60);
		expect(expiredClean(rows, now).map((r) => r.pane)).toEqual(["old"]);
	});
});

describe("closeCleanCommand", () => {
	const agent = { pane: "p1", tab: "tab1", terminal: "t1" };
	const alone = [{ id: "sp1", tabs: [{ id: "tab1", panes: 1 }] }];
	const own = { address: "t1", state: "live", labels: { "herdr.space": "sp1" } };

	it("closes the agent's own space unasked, live as its terminal is", () => {
		expect(closeCleanCommand(agent, alone, [own])).toEqual(["space.close", { id: "sp1", confirmed: true }]);
	});

	it("leaves the app's prompt for a live sub-agent", () => {
		expect(closeCleanCommand(agent, alone, [own, { address: "t2", state: "live", parent: "t1" }])).toEqual(["pane.close", { pane: "p1" }]);
	});

	it("closes just the pane beside another pane", () => {
		expect(closeCleanCommand(agent, [{ id: "sp1", tabs: [{ id: "tab1", panes: 2 }] }], [own])).toEqual(["pane.close", { pane: "p1" }]);
	});
});

describe("closePageCommand", () => {
	const page = { pane: "p1", tab: "tab1" };
	const alone = [{ id: "sp1", tabs: [{ id: "tab1", panes: 1 }] }];
	const closesPane = ["pane.close", { pane: "p1" }];
	const closesSpace = ["space.close", { id: "sp1", confirmed: true }];
	const term = (over: object) => ({ address: "t1", state: "live", labels: {}, ...over });

	it("closes just the pane beside another tab or pane", () => {
		expect(closePageCommand(page, [{ id: "sp1", tabs: [{ id: "tab1", panes: 1 }, { id: "tab2", panes: 1 }] }], [])).toEqual(closesPane);
		expect(closePageCommand(page, [{ id: "sp1", tabs: [{ id: "tab1", panes: 2 }] }], [])).toEqual(closesPane);
	});

	it("closes a space holding only the page, unasked, past finished terminals", () => {
		const finished = term({ state: "finished", labels: { "herdr.space": "sp1" } });
		expect(closePageCommand(page, alone, [finished])).toEqual(closesSpace);
	});

	it("ignores live terminals of other spaces and other apps", () => {
		expect(closePageCommand(page, alone, [term({ labels: { "herdr.space": "sp2" } }), term({ address: "t2" })])).toEqual(closesSpace);
	});

	it("leaves the app's prompt when a live terminal has no pane there", () => {
		expect(closePageCommand(page, alone, [term({ labels: { "herdr.space": "sp1" } })])).toEqual(closesPane);
	});

	it("counts a live sub-agent by its finished parent's space", () => {
		const parent = term({ address: "t1", state: "finished", labels: { "herdr.space": "sp1" } });
		const child = term({ address: "t2", parent: "t1" });
		expect(closePageCommand(page, alone, [parent, child])).toEqual(closesPane);
	});

	it("counts a live sub-agent whose parent is gone", () => {
		expect(closePageCommand(page, alone, [term({ address: "t2", parent: "t9" })])).toEqual(closesPane);
	});

	it("matches a remote space's prefixed id to its terminals' local labels", () => {
		const remote = [{ id: "box/sp1", tabs: [{ id: "box/tab1", panes: 1 }] }];
		const remotePage = { pane: "box/p1", tab: "box/tab1" };
		expect(closePageCommand(remotePage, remote, [term({ address: "box/t1", labels: { "herdr.space": "sp1" } })])).toEqual(["pane.close", { pane: "box/p1" }]);
		expect(closePageCommand(remotePage, remote, [])).toEqual(["space.close", { id: "box/sp1", confirmed: true }]);
	});

	it("follows a remote sub-agent's parent on its own machine", () => {
		const remote = [{ id: "box/sp1", tabs: [{ id: "box/tab1", panes: 1 }] }];
		const remotePage = { pane: "box/p1", tab: "box/tab1" };
		const here = term({ address: "t1", state: "finished", labels: { "herdr.space": "other" } });
		const parent = term({ address: "box/t1", state: "finished", labels: { "herdr.space": "sp1" } });
		const child = term({ address: "box/t2", parent: "t1" });
		expect(closePageCommand(remotePage, remote, [here, parent, child])).toEqual(["pane.close", { pane: "box/p1" }]);
	});

	it("closes just the pane when its space isn't known", () => {
		expect(closePageCommand(page, [], [])).toEqual(closesPane);
	});
});

describe("rowText", () => {
	it("is the launch name with the agent's title, its leading glyph dropped", () => {
		expect(rowText(pane({ name: "mod-test", title: "✳ Herdr sidebar mod" }))).toEqual({ name: "mod-test", detail: "Herdr sidebar mod" });
	});

	it("is the title alone without a launch name", () => {
		expect(rowText(pane({ title: "⠂ Herdr-core launch script dispatch" }))).toEqual({ name: "Herdr-core launch script dispatch", detail: null });
	});

	it("ignores titles that say nothing: paths, user@host, the program's name", () => {
		expect(rowText(pane({ name: "x", title: "~/projects" }))).toEqual({ name: "x", detail: null });
		expect(rowText(pane({ name: "x", title: "me@box: /v" }))).toEqual({ name: "x", detail: null });
		expect(rowText(pane({ title: "Claude Code" }))).toEqual({ name: "Claude Code", detail: null });
		expect(rowText(pane({ program: ZSH, title: "zsh" }))).toEqual({ name: "zsh", detail: null });
	});

	it("drops a launch name that is just its group's agent dir, keeping it as the tooltip", () => {
		const branches = (over: Partial<SidebarPane>) => pane({ cwd: "/v/agents/gx_branches", title: "✳ Galaxy PR 24225", ...over });
		expect(rowText(branches({ name: "gx_branches-4" }))).toEqual({ name: "Galaxy PR 24225", detail: null, tooltip: "gx_branches-4" });
		expect(rowText(branches({ name: "gx_branches" }))).toEqual({ name: "Galaxy PR 24225", detail: null, tooltip: "gx_branches" });
	});

	it("keeps a desk's launch name, with no group header to say which desk it is", () => {
		const duet = (over: Partial<SidebarPane>) => pane({ cwd: "/v/agents/duet", title: "✳ AGENTS.md startup", ...over });
		expect(rowText(duet({ name: "duet" }))).toEqual({ name: "duet", detail: "AGENTS.md startup" });
		expect(rowText(duet({ name: "duet-2", title: "" }))).toEqual({ name: "duet-2", detail: null });
	});

	it("drops a numeric subject (a record number, maybe de-duplicated) when there's a title", () => {
		const reviews = (over: Partial<SidebarPane>) => pane({ cwd: "/v/agents/gx_reviews", title: "✳ Galaxy PR #25131 runtime", ...over });
		expect(rowText(reviews({ name: "gx_reviews-25131" }))).toEqual({ name: "Galaxy PR #25131 runtime", detail: null, tooltip: "gx_reviews-25131" });
		expect(rowText(reviews({ name: "gx_reviews-25131-2" }))).toEqual({ name: "Galaxy PR #25131 runtime", detail: null, tooltip: "gx_reviews-25131-2" });
	});

	it("shows the subject after the agent dir, the full name as the tooltip", () => {
		expect(rowText(pane({ name: "factory-tick", title: "✳ Tick" }))).toEqual({ name: "tick", detail: "Tick", tooltip: "factory-tick" });
		expect(rowText(pane({ name: "factory-tick-2" }))).toEqual({ name: "tick-2", detail: null, tooltip: "factory-tick-2" });
		expect(rowText(pane({ name: "factory-resync-fork", title: "✳ Resync" }))).toEqual({ name: "resync-fork", detail: "Resync", tooltip: "factory-resync-fork" });
	});

	it("keeps a launch name from before the convention, or a generic one with no title to replace it", () => {
		expect(rowText(pane({ name: "fac-resync-2", title: "✳ PROCESS_RESYNC_BRAIN.md" }))).toEqual({ name: "fac-resync-2", detail: "PROCESS_RESYNC_BRAIN.md" });
		expect(rowText(pane({ name: "factory-5" }))).toEqual({ name: "factory-5", detail: null });
		expect(rowText(pane({ name: "factory-5", cwd: "/v/agents/gx_branches", title: "✳ Tick" }))).toEqual({ name: "factory-5", detail: "Tick" });
	});
});

describe("copyableName", () => {
	it("is an agent's launch name, shown or not", () => {
		expect(copyableName(pane({ name: "gx_branches-4", cwd: "/v/agents/gx_branches", title: "✳ Galaxy PR 24225" }))).toBe("gx_branches-4");
		expect(copyableName(pane({ name: "rv-25177" }))).toBe("rv-25177");
	});

	it("is null for shells and unnamed terminals", () => {
		expect(copyableName(pane({ name: "sh", program: ZSH }))).toBeNull();
		expect(copyableName(pane({ title: "✳ Tick" }))).toBeNull();
	});
});

describe("machineIcon", () => {
	const environments = [{ name: "Local", icon: "🏠" }, { name: "chickenstraws", host: "chickenstraws", icon: "🐔" }, { name: "Bare", host: "bare" }];

	it("is the icon of the environment for this machine or the host", () => {
		expect(machineIcon(null, environments)).toBe("🏠");
		expect(machineIcon("chickenstraws", environments)).toBe("🐔");
	});

	it("is null without an icon or environment", () => {
		expect(machineIcon("bare", environments)).toBeNull();
		expect(machineIcon("elsewhere", environments)).toBeNull();
		expect(machineIcon(null, [])).toBeNull();
	});
});

describe("canResume", () => {
	it("is a shell with an agent's session label", () => {
		expect(canResume(pane({ session: "s1", program: ZSH, status: null }))).toBe(true);
		expect(canResume(pane({ session: "s1" }))).toBe(false);
		expect(canResume(pane({ session: null, program: ZSH }))).toBe(false);
		expect(canResume(pane({ session: "s1", program: { key: "nvim", name: "Neovim", agent: false, shell: false } }))).toBe(false);
	});
});

describe("canFork", () => {
	it("is an agent with a session label that isn't working", () => {
		expect(canFork(pane({ session: "s1", status: "done" }))).toBe(true);
		expect(canFork(pane({ session: "s1", status: "blocked" }))).toBe(true);
		expect(canFork(pane({ session: "s1", status: "working" }))).toBe(false);
		expect(canFork(pane({ session: null }))).toBe(false);
		expect(canFork(pane({ session: "s1", program: ZSH }))).toBe(false);
	});
});
