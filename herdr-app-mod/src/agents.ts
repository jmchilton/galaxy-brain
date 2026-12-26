// galaxy-brain sidebar for the Herdr app: every terminal grouped by agent dir, each row
// harness icon, machine icon, launch name · title, and status. Modeled on the shipped `agents` mod.
// + and each agent dir's routines start a new agent (the Chrome native host's newAgent, through the
// herdr-plugin CLI); the same mod draws the sidebar header, the New agent popup and the 🤖 Auto actions popup
// (DISPATCH_CONFIG.yml's auto_actions), chosen by props().view.

import { div, image, svg, View } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { closeOverlay, focused, layout, notify, openOverlay, panes, props, run, setAgentOrder, setShared, shared, spaces, terminals, theme, window } from "herdr";
import type { Routine } from "../../obsidian-plugin/src/agent-routines";
import type { Environment } from "../../obsidian-plugin/src/environments";
import type { AutoActionChange, AutoActionsPanel } from "../../herdr-plugin/src/auto-actions-types";
import { machineOf } from "./context";
import { appHost, host, knownEnvironments, logRenderFailures, refreshEnvironments } from "./host";
import { openRepositoryTab } from "./record-tab";
import { CLEAN_TTL_S, canFork, canResume, cleanLabel, cleanSince, closeCleanCommand, closePageCommand, copyableName, expiredClean, groupPanes, machineIcon, OTHER, type PagePane, pagePanes, RANK, rowText, type SidebarPane } from "./sidebar";

const MOD = "gb-agents";
const ERROR_POLL_MS = 60_000;
const CLEAN_SWEEP_MS = 5 * 60_000;
const PAGES = { id: "grp-pages", label: "Pages" };

interface NewAgentOptions {
	agentDirs: string[];
	profiles: { name: string; agent: string }[];
	/** Names; the first is the default. */
	environments: string[];
	/** Per agent dir. */
	routines: Record<string, Routine[]>;
}

/** Shows the agent board's tab, opening it if needed. */
function openBoard() {
	const open = panes().find((p: any) => p.mod === "gb-board");
	if (open) run("pane.focus", { pane: open.pane });
	else run("tab.new", { name: "🧠 Agents", mod: "gb-board" });
}

/** Starts a blank agent in the dir; a toast says how it went. */
async function newAgent(dir: string, profile?: string, environment?: string, routine?: Routine): Promise<void> {
	const label = routine ? `${routine.label} · ${dir}` : dir;
	notify({ title: `Starting ${label}`, body: [profile, environment].filter(Boolean).join(" · ") || undefined, level: "info", timeout: 3000 });
	try {
		await host({ type: "newAgent", dir, ...(profile ? { profile } : {}), ...(environment ? { environment } : {}), ...(routine ? { name: routine.name, prompt: routine.task.prompt } : {}) });
	} catch (error) {
		notify({ title: `${label} not started`, body: error instanceof Error ? error.message : String(error), level: "error" });
	}
}

/** Forks the agent's session into a new tab of its space (herdr-plugin/src/fork.ts); a toast says how it went. */
async function forkAgent(r: SidebarPane): Promise<void> {
	const label = rowText(r).name;
	notify({ title: `Forking ${label}`, level: "info", timeout: 3000 });
	try {
		const { message } = await appHost({ type: "fork", terminal: r.terminal });
		notify({ title: `Forked ${label}`, body: message, level: "info", timeout: 5000 });
	} catch (error) {
		notify({ title: `${label} not forked`, body: error instanceof Error ? error.message : String(error), level: "error" });
	}
}

/** Resumes the session in the shell that took its agent's place (herdr-plugin/src/resume.ts); a toast says how it went. */
async function resumeAgent(r: SidebarPane): Promise<void> {
	const label = rowText(r).name;
	notify({ title: `Resuming ${label}`, level: "info", timeout: 3000 });
	try {
		await appHost({ type: "resume", terminal: r.terminal });
	} catch (error) {
		notify({ title: `${label} not resumed`, body: error instanceof Error ? error.message : String(error), level: "error" });
	}
}

function smallButton(t: any, id: string, label: El, tooltip: string, action: (cx: Cx) => void): El {
	return div()
		.id(id)
		.flex_none()
		.px(4)
		.rounded(4)
		.text_color(t.dim)
		.cursor_pointer()
		.hover((s: El) => s.bg(t.hover).text_color(t.foreground))
		.tooltip(tooltip)
		.on_click((_e: unknown, cx: Cx) => {
			cx.stop_propagation();
			action(cx);
		})
		.child(label);
}

type Cx = any;
type El = any;

/** One of a row of choices; the chosen one is outlined. */
function choiceChip(t: any, id: string, label: El, on: boolean, tooltip: string, choose: (cx: Cx) => void): El {
	return h_flex()
		.id(id)
		.h(24)
		.px(8)
		.gap(4)
		.flex_none()
		.items_center()
		.rounded(6)
		.border_1()
		.border_color(on ? t.accent : t.border)
		.bg(on ? t.selected : t.popover)
		.cursor_pointer()
		.tooltip(tooltip)
		.on_click((_e: unknown, cx: Cx) => choose(cx))
		.child(label);
}

function find(node: any, id: string): any {
	if (node?.id === id) return node;
	for (const child of node?.children ?? []) {
		const found = find(child, id);
		if (found) return found;
	}
	return null;
}

// The rail goes by the sidebar's width, as in the shipped mods.
const narrow = () => (find(layout(), "sidebar")?.size?.px ?? Infinity) < 160;

// To the rail (on macOS wide enough for the traffic lights), or back to the width it had.
function toggleSidebar() {
	const width = find(layout(), "sidebar")?.size?.px;
	if (!narrow()) setShared("sidebar.width", width);
	setShared("sidebar.collapsed", !narrow());
	run("layout.resize", { id: "sidebar", px: narrow() ? (shared("sidebar.width") ?? 268) : window()?.platform === "macos" ? 76 : 44 });
}

function programIcon(program: any, size: number, color: string): El | null {
	if (!program?.icon) return null;
	return program.tint ? svg(program.icon).size(size).flex_none().text_color(color) : image(program.icon).w(size).h(size).flex_none();
}

function statusMark(t: any, status: string | null, compact = false): El {
	if (status === "working") return svg("mods/workspace-chrome/spinner.svg").size(12).mx(1).flex_none().text_color(t.working).spin(900);
	if (status === "blocked" && compact) return div().size(14).flex_none().rounded(4).bg(`${t.blocked}26`).text_size(10.5).font_bold().text_color(t.blocked).flex().items_center().justify_center().child("!");
	if (status === "blocked") return div().flex_none().px(6).h(18).rounded(5).bg(`${t.blocked}26`).text_size(10.5).font_semibold().text_color(t.blocked).flex().items_center().child("Needs you");
	if (status === "idle") return div().size(7).mx(3).flex_none().rounded(4).border(1.5).border_color(t.idle ?? t.dim);
	return div().size(7).mx(3).flex_none().rounded(4).bg(status === "done" ? t.done : `${t.dim}00`);
}

// A clean finish's ✕ in place of the status mark: nothing to look at, click to close.
function cleanMark(t: any, r: SidebarPane, compact = false): El {
	const hours = Math.max(1, Math.ceil((CLEAN_TTL_S - (nowS() - (r.clean ?? 0))) / 3600));
	return div()
		.id(`gb-ag-clean-${r.pane}`)
		.size(compact ? 14 : 18)
		.flex_none()
		.rounded(compact ? 4 : 5)
		.bg(`${t.done}26`)
		.text_size(compact ? 10 : 12)
		.font_bold()
		.text_color(t.done)
		.flex()
		.items_center()
		.justify_center()
		.cursor_pointer()
		.hover((s: El) => s.bg(`${t.done}55`))
		.tooltip(`Finished clean, nothing to look at. Close it (closes itself in ${hours}h)`)
		.on_mouse_down("left", (_e: unknown, cx: Cx) => cx.stop_propagation())
		.on_click((_e: unknown, cx: Cx) => {
			cx.stop_propagation();
			run(...closeCleanCommand(r, spaces(), terminals()));
		})
		.child("✕");
}

const nowS = () => Math.floor(Date.now() / 1000);

const top = (rows: Array<{ status: string | null }>) => rows.reduce<string | null>((m, r) => ((RANK[r.status ?? ""] ?? 0) > (RANK[m ?? ""] ?? 0) ? r.status : m), null);

export default class GbAgents extends View {
	declare folded: Set<string>;
	/** The row under the pointer, which shows its 📋. */
	declare hovered: string | null;
	declare environments: Environment[];
	declare options: NewAgentOptions | null;
	/** New agent popup: the chosen environment, and the dir whose profiles are shown. */
	declare environment: string | null;
	declare profilesFor: string | null;
	/** Auto actions popup: the panel, the last error, and the action whose profiles are shown. */
	declare auto: AutoActionsPanel | null;
	declare autoError: string | null;
	declare autoProfiles: string | null;

	init(_props: unknown, cx: Cx) {
		if (props()?.view === "header") return;
		if (props()?.view === "auto") {
			this.auto = null;
			this.autoError = null;
			this.autoProfiles = null;
			cx.spawn(async (cx: Cx) => this.loadAuto(cx, { type: "autoActions" }));
			return;
		}
		this.folded = new Set();
		this.hovered = null;
		this.environments = knownEnvironments();
		this.options = null;
		this.environment = null;
		this.profilesFor = null;
		cx.spawn(async (cx: Cx) => {
			const [environments, options] = await Promise.all([refreshEnvironments().catch(() => this.environments), host({ type: "lookup" }).catch(() => null)]);
			this.environments = environments;
			this.options = options;
			this.environment = options?.environments[0] ?? null;
			cx.notify();
		});
		// The sidebar list is the one copy that's always there.
		if (props()?.view === undefined) {
			const logErrors = (cx: Cx) => cx.spawn(async () => appHost({ type: "logStatusErrors" }).catch(() => undefined));
			logErrors(cx);
			cx.timer.every(ERROR_POLL_MS, logErrors);
			// Closes clean finishes past their 4 hours; any that would ask (a live sub-agent) stay for John.
			cx.timer.every(CLEAN_SWEEP_MS, (cx: Cx) => {
				for (const r of expiredClean(this.sidebarPanes(), nowS())) {
					const command = closeCleanCommand(r, spaces(), terminals());
					if (command[0] === "space.close") run(...command);
				}
				cx.notify();
			});
		}
	}

	/** Every pane, with what the rows need from its core terminal. */
	sidebarPanes(): SidebarPane[] {
		const byAddress = new Map<string, any>(terminals().map((one: any) => [one.address, one]));
		const allSpaces = spaces();
		return panes().map((p: any) => {
			const core = p.terminal ? byAddress.get(p.terminal) : undefined;
			return { ...p, title: p.title ?? "", name: core?.name ?? null, machine: machineOf(p.tab, allSpaces), session: core?.labels?.["gb.session"] ?? null, clean: cleanLabel(core?.labels) };
		});
	}

	render(_cx: Cx): El {
		const t = theme();
		if (props()?.view === "new") return this.renderNew(t);
		if (props()?.view === "auto") return this.renderAuto(t);
		if (props()?.view === "header") return this.renderHeader(t);
		const compact = narrow();
		const allSpaces = spaces();
		const shown = focused()?.pane;
		const groups = groupPanes(this.sidebarPanes());
		setAgentOrder(groups.flatMap((g) => g.rows.filter((r) => r.program.agent).map((r) => r.terminal)));
		const pages = pagePanes(panes(), allSpaces.flatMap((space: any) => space.tabs));
		const pageGroup = { ...PAGES, rows: pages };
		const rows = compact
			? [...groups.flatMap((g) => g.rows.map((r) => this.railRow(t, r, shown))), ...pages.map((p) => this.railPage(t, p, shown))]
			: [
					...groups.flatMap((g) => [...(g.header ? [this.header(t, g)] : []), ...(g.header && this.folded.has(g.id) ? [] : g.rows.map((r) => this.row(t, r, shown)))]),
					...(pages.length ? [this.header(t, pageGroup), ...(this.folded.has(PAGES.id) ? [] : pages.map((p) => this.pageRow(t, p, shown)))] : []),
				];
		return v_flex()
			.size_full()
			.min_h(0)
			.bg(t.chrome)
			.border_t(1)
			.border_color(t.border)
			.text_size(13)
			.when(!rows.length && !compact, (el: El) => el.child(div().px(16).pt(14).text_size(12).text_color(t.dim).child("No terminals yet.")))
			.child(v_flex().id("gb-ag-list").flex_1().min_h(0).px(compact ? 0 : 8).pt(6).overflow_y_scrollbar().mode("always").children(rows))
			.when(compact, (el: El) =>
				el.child(
					h_flex()
						.h(28)
						.flex_none()
						.items_center()
						.justify_center()
						.child(div().id("gb-ag-expand").text_size(13).text_color(t.dim).hover((s: El) => s.text_color(t.foreground)).on_click(toggleSidebar).child("»")),
				),
			);
	}

	// The sidebar header: the shipped one's search and collapse, with 🧠, 📚, 🧭 and + (its footer stays shipped).
	renderHeader(t: any): El {
		const collapsed = narrow();
		const mac = window()?.platform === "macos";
		const page = (id: string, tooltip: string, emoji: string, action: () => void) =>
			div()
				.id(id)
				.w(26)
				.flex_none()
				.text_size(18)
				.cursor_pointer()
				.tooltip(tooltip)
				.on_mouse_down("left", (_e: unknown, cx: Cx) => cx.stop_propagation())
				.on_click(action)
				.child(emoji);
		const button = (id: string, tooltip: string, icon: string, action: () => void) =>
			div()
				.id(id)
				.size(26)
				.flex_none()
				.flex()
				.items_center()
				.justify_center()
				.rounded(6)
				.text_color(t.muted)
				.hover((s: El) => s.bg(t.hover).text_color(t.foreground))
				.tooltip(tooltip)
				.on_mouse_down("left", (_e: unknown, cx: Cx) => cx.stop_propagation())
				.on_click(action)
				.child(svg(`mods/workspace-chrome/${icon}.svg`).size(15));
		return h_flex()
			.size_full()
			.bg(t.chrome)
			.pl(collapsed ? 6 : 14)
			.pr(10)
			.gap(4)
			.items_center()
			.when(mac && !window()?.fullscreen && !collapsed, (el: El) => el.pl(76))
			.when(!collapsed, (el: El) =>
				el
					.child(
						h_flex()
							.flex_1()
							.gap(2)
							.child(page("gb-ag-board", "Agent board", "🧠", openBoard))
							.child(page("gb-ag-repos", "Repositories' records", "📚", () => openRepositoryTab()))
							.child(page("gb-ag-go", "Go to a record or repository", "🧭", () => run("mod.open", { name: "gb-go" })))
						.child(page("gb-ag-auto", "Auto actions", "🤖", () => openOverlay({ mod: MOD, kind: "popup", width: 440, props: { view: "auto" } }))),
					)
					.child(button("gb-ag-new", "New agent", "plus", () => openOverlay({ mod: MOD, kind: "popup", width: 340, props: { view: "new" } })))
					.child(button("gb-ag-search", "Search", "search", () => run("mod.open", { name: "picker" }))),
			)
			.when(!(collapsed && mac), (el: El) => el.child(button("gb-ag-toggle", "Collapse sidebar", "sidebar", toggleSidebar)));
	}

	/** A button per routine the agent dir has. */
	routineButtons(t: any, key: string, dir: string, start: (cx: Cx, routine: Routine) => void): El[] {
		return (this.options?.routines?.[dir] ?? []).map((routine, i) => smallButton(t, `gb-rt-${key}-${dir}-${i}`, routine.emoji, `${routine.label} · ${dir}: ${routine.task.prompt}`, (cx) => start(cx, routine)));
	}

	// A group's header folds it; folded, it shows the count and the most urgent state.
	header(t: any, g: { id: string; label: string; rows: Array<{ status: string | null; clean?: number | null }> }): El {
		const open = !this.folded.has(g.id);
		const urgent = top(g.rows.filter((r) => cleanSince({ status: r.status, clean: r.clean ?? null }) === null));
		return h_flex()
			.id(g.id)
			.px(8)
			.pt(8)
			.h(30)
			.flex_none()
			.gap(6)
			.items_center()
			.text_size(11)
			.font_medium()
			.text_color(t.dim)
			.cursor_pointer()
			.hover((s: El) => s.text_color(t.foreground))
			.on_click((_e: unknown, cx: Cx) => {
				open ? this.folded.add(g.id) : this.folded.delete(g.id);
				cx.notify();
			})
			.child(div().truncate().child(g.label))
			.child(div().child(String(g.rows.length)))
			.child(div().flex_1())
			.when(g.label !== OTHER && Boolean(this.options?.agentDirs.includes(g.label)), (el: El) =>
				el
					.children(this.routineButtons(t, "group", g.label, (cx, routine) => cx.spawn(async () => newAgent(g.label, routine.task.profile, undefined, routine))))
					.child(smallButton(t, `gb-ag-add-${g.label}`, "+", `New ${g.label} agent`, () => void newAgent(g.label))),
			)
			.when(!open, (el: El) =>
				el
					.when(Boolean(urgent && urgent !== "idle"), (el: El) => el.child(statusMark(t, urgent, true)))
					.child(svg("mods/workspace-chrome/chevron-right.svg").size(11).flex_none()),
			);
	}

	row(t: any, r: SidebarPane, shown: string | null | undefined): El {
		const { name, detail, tooltip } = rowText(r);
		const pic = programIcon(r.program, 16, t.foreground);
		const where = machineIcon(r.machine, this.environments);
		const on = r.pane === shown;
		const clean = cleanSince(r) !== null;
		const idle = ((r.status === "idle" || !r.status) && !on) || (clean && !on);
		const copy =(on || r.pane === this.hovered) && copyableName(r);
		return h_flex()
			.id(`gb-ag-${r.pane}`)
			.px(8)
			.h(30)
			.flex_none()
			.rounded(8)
			.items_center()
			.gap(7)
			.when(on, (el: El) => el.bg(t.selected))
			.cursor_pointer()
			.hover((s: El) => s.bg(t.hover))
			.when(Boolean(tooltip), (el: El) => el.tooltip(tooltip))
			.on_hover((hovered: boolean, cx: Cx) => {
				if (hovered) this.hovered = r.pane;
				else if (this.hovered === r.pane) this.hovered = null;
				cx.notify();
			})
			.on_click(() => run("pane.focus", { pane: r.pane }))
			.when(Boolean(pic), (el: El) => el.child(pic))
			.when(Boolean(where), (el: El) => el.child(div().flex_none().text_size(12).child(where)))
			.when(!where && Boolean(r.machine), (el: El) => el.child(div().flex_none().text_size(10).text_color(t.dim).child(r.machine)))
			.child(
				h_flex()
					.flex_1()
					.min_w(0)
					.gap(5)
					.items_center()
					.child(div().min_w(0).max_w(detail ? 120 : 200).truncate().text_color(idle ? t.muted : t.foreground).child(name))
					.when(Boolean(detail), (el: El) => el.child(div().flex_1().min_w(0).truncate().text_color(t.dim).child(`· ${detail}`))),
			)
			.when(Boolean(copy), (el: El) =>
				el.child(
					smallButton(t, `gb-ag-copy-${r.pane}`, "📋", `Copy ${copy}`, (cx) => {
						cx.write_to_clipboard(copy);
						notify({ title: `Copied ${copy}`, level: "info", timeout: 2000 });
					}),
				),
			)
			.when(canFork(r), (el: El) => el.child(smallButton(t, `gb-ag-fork-${r.pane}`, "⑂", "Fork this session into a new tab", () => void forkAgent(r))))
			.when(canResume(r), (el: El) => el.child(smallButton(t, `gb-ag-resume-${r.pane}`, "↻", "Its agent is gone: resume the session here", () => void resumeAgent(r))))
			.child(clean ? cleanMark(t, r) : statusMark(t, r.status));
	}

	railRow(t: any, r: SidebarPane, shown: string | null | undefined): El {
		const pic = programIcon(r.program, 14, t.foreground);
		return h_flex()
			.id(`gb-ag-${r.pane}`)
			.h(26)
			.px(8)
			.flex_none()
			.items_center()
			.justify_between()
			.when(r.pane === shown, (el: El) => el.bg(t.selected))
			.hover((s: El) => s.bg(t.hover))
			.on_click(() => run("pane.focus", { pane: r.pane }))
			.child(pic ?? div())
			.child(h_flex().w(14).flex_none().items_center().justify_center().child(cleanSince(r) !== null ? cleanMark(t, r, true) : statusMark(t, r.status, true)));
	}

	pageRow(t: any, p: PagePane, shown: string | null | undefined): El {
		return h_flex()
			.id(`gb-ag-${p.pane}`)
			.px(8)
			.h(30)
			.flex_none()
			.rounded(8)
			.items_center()
			.gap(7)
			.when(p.pane === shown, (el: El) => el.bg(t.selected))
			.cursor_pointer()
			.hover((s: El) => s.bg(t.hover))
			.on_click(() => run("pane.focus", { pane: p.pane }))
			.child(div().flex_1().min_w(0).truncate().text_color(p.pane === shown ? t.foreground : t.muted).child(p.name))
			.child(smallButton(t, `gb-ag-close-${p.pane}`, "✕", "Close", () => run(...closePageCommand(p, spaces(), terminals()))));
	}

	railPage(t: any, p: PagePane, shown: string | null | undefined): El {
		return h_flex()
			.id(`gb-ag-${p.pane}`)
			.h(26)
			.px(8)
			.flex_none()
			.items_center()
			.when(p.pane === shown, (el: El) => el.bg(t.selected))
			.hover((s: El) => s.bg(t.hover))
			.tooltip(p.name)
			.on_click(() => run("pane.focus", { pane: p.pane }))
			.child([...p.name][0] ?? "");
	}

	// Popup: the machine, then each agent dir with its routines, ⚡ (default profile) and ⚙️ (pick a profile).
	renderNew(t: any): El {
		const options = this.options;
		const overlay = props()?.overlay;
		const start = (cx: Cx, dir: string, profile?: string, routine?: Routine) => {
			const environment = this.environment ?? undefined;
			closeOverlay(overlay);
			cx.spawn(async () => newAgent(dir, profile, environment, routine));
		};
		const row = (id: string, label: El) => h_flex().id(id).h(28).px(8).gap(6).items_center().rounded(6).hover((s: El) => s.bg(t.hover)).child(label);
		const machines = (options?.environments ?? []).map((name) => {
			const on = name === this.environment;
			const icon = this.environments.find((e) => e.name === name)?.icon;
			return choiceChip(t, `gb-env-${name}`, [icon, name].filter(Boolean).join(" "), on, `Start it on ${name}`, (cx) => {
				this.environment = name;
				cx.notify();
			});
		});
		const body = !options
			? [div().px(8).py(6).text_color(t.dim).child("Loading…")]
			: this.profilesFor
				? [
						row("gb-pf-back", div().text_color(t.dim).child(`‹ ${this.profilesFor}`)).cursor_pointer().on_click((_e: unknown, cx: Cx) => {
							this.profilesFor = null;
							cx.notify();
						}),
						...options.profiles.map((p, i) =>
							row(`gb-pf-${i}`, div().flex_1().truncate().child(p.name))
								.child(div().text_size(11).text_color(t.dim).child(p.agent))
								.cursor_pointer()
								.on_click((_e: unknown, cx: Cx) => start(cx, this.profilesFor!, p.name)),
						),
					]
				: options.agentDirs.map((dir) =>
						row(`gb-dir-${dir}`, div().flex_1().truncate().child(dir))
							.children(this.routineButtons(t, "new", dir, (cx, routine) => start(cx, dir, routine.task.profile, routine)))
							.child(smallButton(t, `gb-dir-go-${dir}`, "⚡", "Blank agent, default profile", (cx) => start(cx, dir)))
							.child(
								smallButton(t, `gb-dir-pf-${dir}`, "⚙️", "Pick a profile", (cx) => {
									this.profilesFor = dir;
									cx.notify();
								}),
							),
					);
		return v_flex()
			.id("gb-new")
			.w_full()
			.p(8)
			.gap(2)
			.bg(t.popover)
			.text_size(12.5)
			.text_color(t.foreground)
			.child(div().px(8).pb(4).text_size(11).text_color(t.dim).child("New agent"))
			.when(machines.length > 1, (el: El) => el.child(h_flex().px(6).pb(6).gap(6).children(machines)))
			.children(body);
	}

	/** Answers the request into the popup; an edit answers false when its action is gone. */
	async loadAuto(cx: Cx, request: { type: "autoActions" } | ({ type: "setAutoAction" } & AutoActionChange)) {
		try {
			const panel = await appHost(request);
			if (panel === false) throw new Error("That action is no longer in DISPATCH_CONFIG.yml.");
			this.auto = panel;
			this.autoError = null;
		} catch (error) {
			this.autoError = error instanceof Error ? error.message : String(error);
		}
		cx.notify();
	}

	// Popup: each auto action with its switch, machine and profile, written straight to DISPATCH_CONFIG.yml.
	renderAuto(t: any): El {
		const panel = this.auto;
		const set = (cx: Cx, change: AutoActionChange) => cx.spawn(async (cx: Cx) => this.loadAuto(cx, { type: "setAutoAction", ...change }));
		const label = (text: string) => div().w(56).flex_none().text_size(11).text_color(t.dim).child(text);
		const actions = (panel?.actions ?? []).map((a, i) => {
			const choosing = this.autoProfiles === a.name;
			const fallback = `${a.launcherProfile ?? "first profile"} (launcher's)`;
			return v_flex()
				.id(`gb-auto-${i}`)
				.p(8)
				.gap(6)
				.rounded(8)
				.border_1()
				.border_color(t.border)
				.child(
					h_flex()
						.gap(8)
						.items_center()
						.child(
							div()
								.id(`gb-auto-on-${i}`)
								.flex_none()
								.text_size(15)
								.cursor_pointer()
								.tooltip(a.enabled ? "On: agents start it. Click to turn it off" : "Off: records wait for John. Click to turn it on")
								.on_click((_e: unknown, cx: Cx) => set(cx, { name: a.name, enabled: !a.enabled }))
								.child(a.enabled ? "☑" : "☐"),
						)
						.child(div().flex_none().font_medium().text_color(a.enabled ? t.foreground : t.muted).child(a.name))
						.child(div().flex_1().min_w(0).truncate().text_color(t.dim).child(a.launcherLabel ?? a.launcher)),
				)
				.when(Boolean(a.error), (el: El) => el.child(div().text_size(11.5).text_color(t.blocked).child(`⚠️ ${a.error}`)))
				.child(
					h_flex()
						.gap(6)
						.flex_wrap()
						.items_center()
						.child(label("Where"))
						.children(
							(panel?.environments ?? []).map((e) =>
								choiceChip(t, `gb-auto-env-${i}-${e.name}`, [e.icon, e.name].filter(Boolean).join(" "), e.name === a.environment, `Start it on ${e.name}`, (cx) => set(cx, { name: a.name, environment: e.name })),
							),
						),
				)
				.child(
					h_flex()
						.gap(6)
						.items_center()
						.child(label("Profile"))
						.child(
							choiceChip(t, `gb-auto-pf-${i}`, `${a.profile ?? fallback} ▾`, choosing, "Pick a profile", (cx) => {
								this.autoProfiles = choosing ? null : a.name;
								cx.notify();
							}),
						),
				)
				.when(choosing, (el: El) =>
					el.child(
						h_flex()
							.pl(62)
							.gap(4)
							.flex_wrap()
							.child(choiceChip(t, `gb-auto-pf-${i}-default`, fallback, !a.profile, "Follow the launcher's profile", (cx) => set(cx, { name: a.name, profile: null })))
							.children((panel?.profiles ?? []).map((name, n) => choiceChip(t, `gb-auto-pf-${i}-${n}`, name, a.profile === name, `Use ${name}`, (cx) => set(cx, { name: a.name, profile: name })))),
					),
				);
		});
		return v_flex()
			.id("gb-auto")
			.w_full()
			.max_h(560)
			.overflow_y_scroll()
			.p(10)
			.gap(8)
			.bg(t.popover)
			.text_size(12.5)
			.text_color(t.foreground)
			.child(h_flex().items_baseline().gap(6).child(div().font_semibold().child("Auto actions")).child(div().text_size(11).text_color(t.dim).child("DISPATCH_CONFIG.yml")))
			.when(Boolean(this.autoError), (el: El) => el.child(div().text_size(11.5).text_color(t.blocked).child(`⛔ ${this.autoError}`)))
			.when(!panel && !this.autoError, (el: El) => el.child(div().text_color(t.dim).child("Loading…")))
			.when(Boolean(panel) && actions.length === 0, (el: El) => el.child(div().text_color(t.dim).child("No auto actions configured.")))
			.children(actions)
			.child(div().text_size(11).text_color(t.dim).child("Agents start these with scripts/auto_action.sh. This edits this machine's copy: commit and push it for agents on other machines."));
	}
}

logRenderFailures(MOD, GbAgents);
