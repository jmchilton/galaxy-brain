// Resume an agent's session (hc_session_label.sh's labels) in its own terminal, where the agent was lost and a shell took its place.

import type { AgentKind } from "../../obsidian-plugin/src/launchers";
import type { Environment } from "../../obsidian-plugin/src/environments";
import { HARNESSES, type HcTerminal, hcJson } from "./fork";
import type { HostDeps } from "./native-host";

export interface ResumeDeps {
	run: HostDeps["run"];
	/** Runs a command that only reads. */
	query: HostDeps["run"];
	vaultRoot: string;
	environments: Environment[];
}

const SCRIPT = "agents/_shared/scripts/resume_agent.sh";
const SHELLS = new Set(["bash", "dash", "fish", "sh", "zsh"]);

/** One word for a POSIX shell or fish, quoted unless plainly safe. */
const word = (arg: string) => (/^[\w@%+=:,./-]+$/.test(arg) ? arg : `'${arg.replace(/'/g, "'\\''")}'`);

/** The command line to type into the terminal's shell; throws why it can't be resumed. */
export function resumeCommand(source: HcTerminal, vaultRoot: string, environments: Environment[]): string {
	const labels = source.labels ?? {};
	const shown = source.name ?? source.address;
	const harness = labels["gb.harness"] as AgentKind | undefined;
	const session = labels["gb.session"];
	if (!session) throw new Error(`${shown} has no session label`);
	if (!harness || !HARNESSES.includes(harness)) throw new Error(`${shown}: unknown harness ${harness}`);
	const running = source.foreground?.name;
	if (!running || !SHELLS.has(running)) throw new Error(`${shown} is running ${running ?? "nothing"}, not a shell`);
	const slash = source.address.lastIndexOf("/");
	const machine = slash < 0 ? null : source.address.slice(0, slash);
	const vault = machine ? environments.find((env) => env.host === machine)?.vault : vaultRoot;
	if (!vault) throw new Error(`${machine} has no vault in ENVIRONMENTS.yml`);
	const flags = (labels["gb.flags"] ?? "").split(" ").filter(Boolean);
	const command = ["sh", `${vault}/${SCRIPT}`, harness, session, labels["gb.transcript"] ?? "", ...flags].map((arg) => (arg ? word(arg) : "''"));
	// The session belongs to the directory it started in, which the shell may have left.
	return source.cwd ? `cd ${word(source.cwd)} && ${command.join(" ")}` : command.join(" ");
}

export function resume(deps: ResumeDeps, terminal: string): { message: string } {
	const source: HcTerminal = hcJson(deps.query(["hc", "get", terminal, "--json"]), "hc get");
	const shown = source.name ?? terminal;
	const command = resumeCommand(source, deps.vaultRoot, deps.environments);
	const transcript = source.labels?.["gb.transcript"];
	const machine = terminal.includes("/") ? terminal.slice(0, terminal.lastIndexOf("/")) : null;
	if (transcript && deps.query(["hc", "exec", ...(machine ? ["--on", machine] : []), "test", "-f", transcript]).status !== 0) {
		throw new Error(`${shown}'s transcript isn't on disk, so it can't be resumed`);
	}
	hcJson(deps.run(["hc", "send", "--json", terminal, command]), "hc send");
	return { message: `Resumed ${shown}` };
}
