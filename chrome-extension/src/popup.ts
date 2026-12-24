// Toolbar popup: launchers for the current tab's GitHub PR or issue, plus new blank agents.
// It opens as an outline, then shows the vault's records, then any branch record GitHub's head branch adds.
// All vault reads and launches go through the native host in herdr-plugin/src/native.ts.

const HOST = "org.galaxybrain.launcher";

interface Launcher { label: string; agentDir: string; name: string; prompt: string; profile: string }
interface LookupRecord { key: string; repo: string; kind: string; status: string; name: string; title: string; github?: string; obsidian?: string; launchers: Launcher[] }
interface Profile { name: string; agent: string; args: string[] }
interface Lookup { ref?: { repo: string; kind: string; name: string }; records: LookupRecord[]; profiles: Profile[]; environments: string[]; agentDirs: string[] }

const app = document.getElementById("app")!;
const statusLine = document.getElementById("status")!;

async function send<T>(request: object): Promise<T> {
	const reply = (await chrome.runtime.sendNativeMessage(HOST, request)) as { ok: boolean; result?: T; error?: string } | undefined;
	if (!reply) throw new Error(chrome.runtime.lastError?.message ?? "no reply from native host");
	if (!reply.ok) throw new Error(reply.error);
	return reply.result as T;
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, props: Record<string, unknown> = {}, ...children: (Node | string)[]): HTMLElementTagNameMap[K] {
	const node: HTMLElementTagNameMap[K] = Object.assign(document.createElement(tag), props);
	node.append(...children);
	return node;
}

const button = (label: string, onclick: () => void, className = "") => el("button", { textContent: label, onclick, className });

function show(message: string, isError = false) {
	statusLine.textContent = message;
	statusLine.className = isError ? "error" : "";
}

async function run(label: string, request: object) {
	show(`${label}…`);
	try {
		show((await send<{ message: string }>(request)).message);
	} catch (error) {
		show(String(error instanceof Error ? error.message : error), true);
	}
}

function profileSelect(profiles: Profile[], selected?: string) {
	const select = el("select");
	for (const p of profiles) select.append(el("option", { value: p.name, textContent: `${p.name} — ${p.agent} ${p.args.join(" ")}`, selected: p.name === selected }));
	return select;
}

/** Environment picker, or nothing with only one environment. */
function environmentSelect(environments: string[]) {
	const select = el("select");
	for (const name of environments) select.append(el("option", { value: name, textContent: `Run on: ${name}` }));
	const value = () => (environments.length > 1 ? { environment: select.value } : {});
	return { nodes: environments.length > 1 ? [select] : [], value };
}

function launchView(data: Lookup, url: string, record: LookupRecord, index: number) {
	const launcher = record.launchers[index]!;
	const select = profileSelect(data.profiles, launcher.profile);
	const environment = environmentSelect(data.environments);
	const prompt = el("textarea", { value: launcher.prompt });
	app.replaceChildren(
		el("h1", {}, `${launcher.label}`),
		el("div", { className: "meta" }, `${record.repo} ${record.kind} ${record.name} → ${launcher.agentDir} as ${launcher.name}`),
		select,
		...environment.nodes,
		prompt,
		el("div", {}, button("🚀 Launch", () => run("Launching", { type: "launch", url, record: record.key, launcher: index, profile: select.value, ...environment.value(), prompt: prompt.value }), "primary"), button("Back", () => mainView(data, url))),
	);
}

function newAgentView(data: Lookup, url: string, dir: string) {
	const select = profileSelect(data.profiles);
	const environment = environmentSelect(data.environments);
	app.replaceChildren(
		el("h1", {}, `New ${dir} agent`),
		select,
		...environment.nodes,
		el("div", {}, button("🚀 Launch", () => run("Launching", { type: "newAgent", dir, profile: select.value, ...environment.value() }), "primary"), button("Back", () => mainView(data, url))),
	);
}

function recordCard(data: Lookup, url: string, record: LookupRecord) {
	const links = el("div", {});
	if (record.github) links.append(button("🌐 GitHub", () => run("Opening", { type: "open", url: record.github! })));
	if (record.obsidian) links.append(button("📓 Obsidian", () => run("Opening", { type: "open", url: record.obsidian! })));
	return el(
		"div",
		{ className: "record" },
		el("div", { className: "title" }, record.title),
		el("div", { className: "meta" }, `${record.repo} · ${record.kind} · ${record.status}`),
		el("div", {}, ...record.launchers.map((l, i) => button(l.label, () => launchView(data, url, record, i)))),
		links,
	);
}

/** Placeholder bars, before the host replies. */
function outline(record: boolean): Node[] {
	const bars = (className: string, ...widths: number[]) => widths.map((width) => el("div", { className: `wait ${className}`, style: `width: ${width}px` }));
	return [
		el("h1", {}, "Galaxy Brain"),
		...(record ? [el("div", { className: "record" }, ...bars("text", 260, 140), ...bars("button", 96, 72, 112, 84, 104, 90, 76))] : []),
		el("h2", {}, "New agent"),
		...Array.from({ length: 16 }, (_, i) => 90 + ((i * 37) % 60)).map((width) => el("div", { className: "row" }, ...bars("button", 30, 30, width))),
	];
}

function heading(ref: NonNullable<Lookup["ref"]>) {
	if (ref.kind === "branches") return `${ref.repo} branch ${ref.name}`;
	return `${ref.repo} ${ref.kind === "reviews" ? "PR" : "issue"} #${ref.name}`;
}

/** Asking GitHub for the PR's head branch, which can add a branch record. */
let checking = false;

function mainView(data: Lookup, url: string) {
	const ref = data.ref;
	app.replaceChildren(
		el("h1", { id: "main", className: checking ? "checking" : "", title: checking ? "Checking GitHub for its branch record" : "" }, ref ? heading(ref) : "Galaxy Brain"),
		...data.records.map((r) => recordCard(data, url, r)),
		...(data.records.length ? [] : [el("div", { className: "meta" }, ref ? "No record for this branch." : "Not a PR, issue or branch of a galaxy-brain repository.")]),
		el("h2", {}, "New agent"),
		...data.agentDirs.map((dir) =>
			el("div", { className: "row" }, button("⚡", () => run("Launching", { type: "newAgent", dir })), button("⚙️", () => newAgentView(data, url, dir)), el("span", { className: "label" }, dir)),
		),
	);
}

/** Adds what the slower lookup found in place, so open views' Back shows it too; new records go last, so buttons don't move. */
async function checkHeadBranch(data: Lookup, url: string) {
	const full = await send<Lookup>({ type: "lookup", url }).catch(() => null);
	checking = false;
	if (full) {
		const kept = data.records.filter((r) => full.records.some((one) => one.key === r.key));
		data.records = [...kept, ...full.records.filter((r) => !kept.some((one) => one.key === r.key))];
	}
	if (document.getElementById("main")) mainView(data, url);
}

async function main() {
	const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
	const url = tab?.url ?? "";
	app.replaceChildren(...outline(/^https:\/\/github\.com\/[^/]+\/[^/]+\/(pull|issues|tree|commits|compare)\//.test(url)));
	try {
		const data = await send<Lookup>({ type: "lookup", url, quick: true });
		checking = data.ref?.kind === "reviews";
		mainView(data, url);
		if (checking) void checkHeadBranch(data, url);
	} catch (error) {
		app.textContent = "";
		show(`${error instanceof Error ? error.message : error}\nRun \`make chrome-native-install\` in galaxy-brain?`, true);
	}
}

void main();

export {};
