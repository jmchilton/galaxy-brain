// The gb-agents sidebar's model: terminals grouped by galaxy-brain agent dir.

import type { Environment } from "../../obsidian-plugin/src/environments";
import { agentContext } from "./context";

export interface SidebarPane {
	pane: string;
	terminal: string | null;
	cwd: string | null;
	status: string | null;
	title: string;
	program: { key: string; name: string; agent: boolean; shell: boolean };
	/** The terminal's launch name (`hc run --name`). */
	name: string | null;
	machine: string | null;
	/** Its gb.session label (hc_session_label.sh). */
	session: string | null;
	tab: string;
	/** Its gb.clean label (QUIET_FINISH.md), epoch seconds. */
	clean: number | null;
}

export const CLEAN_TTL_S = 4 * 60 * 60;
const UNSETTLED = new Set(["working", "blocked", "error"]);

/** The gb.clean label's epoch seconds; null when absent or not a time. */
export function cleanLabel(labels: Record<string, string> | undefined): number | null {
	const value = labels?.["gb.clean"];
	return value && /^\d+$/.test(value) ? Number(value) : null;
}

/** When the agent finished clean, unless it's working or needs a person again. */
export const cleanSince = (p: Pick<SidebarPane, "status" | "clean">): number | null => (p.clean !== null && !UNSETTLED.has(p.status ?? "") ? p.clean : null);

/** Clean rows old enough for the sidebar to close. */
export const expiredClean = (rows: SidebarPane[], nowS: number): SidebarPane[] => rows.filter((r) => {
	const since = cleanSince(r);
	return since !== null && nowS - since >= CLEAN_TTL_S;
});

/** The name a 📋 button copies, for addressing the agent from another: its launch name. */
export const copyableName = (p: SidebarPane): string | null => (p.program.agent && p.name) || null;

/** Gets a ⑂ fork button: an agent with a session that isn't mid-turn. */
export const canFork = (p: SidebarPane): boolean => p.program.agent && Boolean(p.session) && p.status !== "working";

/** Gets a ↻ resume button: a shell where an agent with a session was, e.g. hc's replacement after a restart. */
export const canResume = (p: SidebarPane): boolean => p.program.shell && Boolean(p.session);

export interface SidebarGroup {
	id: string;
	label: string;
	/** False for the desks, shown as top-level rows. */
	header: boolean;
	rows: SidebarPane[];
}

export const OTHER = "Other";
const DESKS_LABEL = "Desks";
/** Agent dirs that include _shared/DESK.md. */
const DESKS = new Set(["duet", "telegram"]);
export const RANK: Record<string, number> = { blocked: 4, done: 3, working: 2, idle: 1 };

/** The agent dir an agent pane, or the shell left where one was, is grouped under; null for other shells and agents elsewhere. */
const agentDirOf = (p: SidebarPane): string | null => ((p.program.agent || canResume(p)) && agentContext(p.cwd)?.agentDir) || null;

const isDesk = (p: SidebarPane): boolean => DESKS.has(agentDirOf(p) ?? "");

/** Desk agents first, headerless; then terminals by agent dir, alphabetically; other shells and agents elsewhere go in Other, last. Rows keep pane order, so they don't jump on status changes. */
export function groupPanes(panes: SidebarPane[]): SidebarGroup[] {
	const groups = new Map<string, SidebarPane[]>();
	for (const p of panes) {
		if (!p.terminal) continue;
		const label = isDesk(p) ? DESKS_LABEL : (agentDirOf(p) ?? OTHER);
		groups.set(label, [...(groups.get(label) ?? []), p]);
	}
	const last = (label: string) => (label === DESKS_LABEL ? -1 : Number(label === OTHER));
	return [...groups]
		.sort(([a], [b]) => last(a) - last(b) || a.localeCompare(b))
		.map(([label, rows]) => ({ id: `grp-${label}`, label, header: label !== DESKS_LABEL, rows }));
}

export interface PagePane {
	pane: string;
	tab: string;
	name: string;
	status: null;
}

/** Mod panes (the board, a record, a review), by their tab's name; the `gb` layout has no tab bar to find them. */
export function pagePanes(panes: Array<{ pane: string; terminal: string | null; mod?: string; tab: string }>, tabs: Array<{ id: string; name: string }>): PagePane[] {
	return panes
		.filter((p) => p.mod?.startsWith("gb-") && !p.terminal)
		.map((p) => ({ pane: p.pane, tab: p.tab, name: tabs.find((tab) => tab.id === p.tab)?.name ?? p.mod!, status: null as null }))
		.sort((a, b) => a.name.localeCompare(b.name));
}

interface CoreTerminal {
	address: string;
	state: string;
	parent?: string | null;
	labels?: Record<string, string>;
}

const SPACE_LABEL = "herdr.space";
/** Remote ids are `<machine>/<id>`; labels and parents may hold just the id. */
const localId = (id: string) => id.slice(id.lastIndexOf("/") + 1);

/** The space a terminal's label or, for a sub-agent, its ancestors' name. Undefined when none does. */
function labeledSpace(terminal: CoreTerminal, terminals: CoreTerminal[]): string | undefined {
	const machine = terminal.address.slice(0, terminal.address.lastIndexOf("/") + 1);
	let at: CoreTerminal | undefined = terminal;
	while (at) {
		const space: string | undefined = at.labels?.[SPACE_LABEL];
		if (space) return space;
		const parent: string | null | undefined = at.parent;
		at = parent ? terminals.find((one) => one.address === machine + localId(parent)) : undefined;
	}
	return undefined;
}

/**
 * The command behind a page's ✕. A space's last pane closes the space, which asks; with no live terminal
 * in it there's nothing to ask about. A live one could have no pane, so that case keeps the prompt.
 */
export function closePageCommand(
	page: Pick<PagePane, "pane" | "tab">,
	spaces: Array<{ id: string; tabs: Array<{ id: string; panes: number }> }>,
	terminals: CoreTerminal[],
): [string, object] {
	const space = spaces.find((one) => one.tabs.some((tab) => tab.id === page.tab));
	const lastPane = space?.tabs.length === 1 && space.tabs[0]!.panes === 1;
	const id = space && localId(space.id);
	const live = terminals.some((t) => {
		if (t.state !== "live") return false;
		const labeled = labeledSpace(t, terminals);
		return labeled ? localId(labeled) === id : Boolean(t.parent);
	});
	return lastPane && !live ? ["space.close", { id: space.id, confirmed: true }] : ["pane.close", { pane: page.pane }];
}

/** The command behind a clean agent's ✕: as a page's, but its own terminal needs no prompt. */
export const closeCleanCommand = (
	agent: Pick<SidebarPane, "pane" | "tab" | "terminal">,
	spaces: Array<{ id: string; tabs: Array<{ id: string; panes: number }> }>,
	terminals: CoreTerminal[],
): [string, object] => closePageCommand(agent, spaces, terminals.filter((t) => t.address !== agent.terminal));

/** The program's title when it says something: no leading glyph, not a path, user@host or the program's name. */
function telling(p: SidebarPane): string | null {
	if (/^\s*[~/]/.test(p.title) || p.title.includes("@")) return null;
	const title = p.title.replace(/^[^\p{L}\p{N}]+/u, "").trim();
	if (!title) return null;
	const lower = title.toLowerCase();
	return lower === p.program.name.toLowerCase() || lower === p.program.key ? null : title;
}

/** A launch name's subject past `<agent dir>-` (launch_agent.sh); "" for the bare dir, null for names outside that form. */
function subject(p: SidebarPane): string | null {
	const dir = agentDirOf(p);
	if (!dir || !p.name) return null;
	if (p.name === dir) return "";
	return p.name.startsWith(`${dir}-`) ? p.name.slice(dir.length + 1) : null;
}

/** A desk's launch name plus the title; else the launch name's subject plus the title (full name as tooltip); a bare or numeric subject gives way to the title; else the title, else the program. */
export function rowText(p: SidebarPane): { name: string; detail: string | null; tooltip?: string } {
	const detail = telling(p);
	if (p.name && isDesk(p)) return { name: p.name, detail };
	const rest = subject(p);
	if (p.name && rest !== null && /^[\d-]*$/.test(rest)) return detail ? { name: detail, detail: null, tooltip: p.name } : { name: p.name, detail: null };
	if (p.name && rest) return { name: rest, detail, tooltip: p.name };
	if (p.name) return { name: p.name, detail };
	return { name: detail ?? p.program.name, detail: null };
}

/** The icon of the environment on this machine (no host) or on the named host. */
export function machineIcon(machine: string | null, environments: Pick<Environment, "host" | "icon">[]): string | null {
	return environments.find((env) => (machine ? env.host === machine : env.host === undefined))?.icon ?? null;
}
