// `app` requests, for the Herdr app's mods only, not Chrome: note edits, the findings and branch PR panels, environments and auto actions, which keep the YAML
// parser out of the app's one script heap, repository listings, the error log, and forking or resuming an agent's session.

import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { parse, stringify } from "yaml";
import { tasksPath } from "../../obsidian-plugin/src/agent-routines";
import { isCrackFile, setMissedPrReviewed } from "../../obsidian-plugin/src/missed-prs";
import { removeTask, snoozeTask } from "../../obsidian-plugin/src/task-list";
import { type AutoActionChange, autoActionsPanel, DISPATCH_CONFIG_PATH, editAutoAction } from "./auto-actions";
import { branchPanel, branchTitleEdit } from "./branch-host";
import { type ErrorLogDeps, logRenderFailure, logStatusErrors } from "./error-log";
import { findingsCheck, findingsCommit, findingsEdit, findingsPanel } from "./findings-host";
import type { FindingsEdit } from "./findings-types";
import { fork, newIds, sleepSync } from "./fork";
import { spawnRun } from "./host-run";
import { agentDirs } from "./native-host";
import { recordIndex, repositoryPage } from "./repository-host";
import type { RepositoryPageRequest } from "./repository-types";
import { resume } from "./resume";
import { loadEnvironments, writeAtomic } from "./vault";

/** Its `source` is the agent dir whose TASKS.md lists it. */
interface TaskRef {
	prompt: string;
	agentDir: string;
	source: string;
}

export type AppRequest =
	| { type: "environments" }
	| { type: "recordIndex" }
	| ({ type: "repositoryPage" } & RepositoryPageRequest)
	/** These edits answer false when the entry or note is gone. */
	| { type: "removeTask"; task: TaskRef }
	| { type: "snoozeTask"; task: TaskRef; day: string }
	| { type: "markPrReviewed"; path: string; pr: number }
	| { type: "findings"; ref: string }
	/** These answer the new panel, or false when the finding is gone. */
	| ({ type: "setFindingInclude" } & FindingsEdit)
	| ({ type: "setFindingAction" } & FindingsEdit)
	/** Started, then polled for its result. */
	| { type: "findingsCheck"; ref: string; check: "start" | "result" }
	| { type: "findingsCommit"; ref: string; sha: string }
	| { type: "branchPanel"; ref: string }
	/** Answers the new panel; a null title clears it. */
	| { type: "setBranchTitle"; ref: string; title: string | null }
	| { type: "autoActions" }
	/** Answers the new panel, or false when the action is gone. */
	| ({ type: "setAutoAction" } & AutoActionChange)
	| { type: "logRenderFailure"; mod: string; message: string }
	| { type: "logStatusErrors" }
	/** An hc terminal address, e.g. t7 or box/t7. */
	| { type: "fork"; terminal: string }
	| { type: "resume"; terminal: string };

export interface AppHostDeps extends ErrorLogDeps {
	vaultRoot: string;
}

/** Unwrapped, so an edit leaves other entries' lines alone and paths stay greppable. */
const unwrapped = (data: unknown) => stringify(data, { lineWidth: 0 });

/** False when there's no note or `change` finds nothing to change; a write loses to any change made since the read. */
export function editNote(vaultRoot: string, path: string, change: (note: string) => string | undefined): boolean {
	const file = join(vaultRoot, path);
	if (!existsSync(file)) return false;
	const note = readFileSync(file, "utf8");
	const updated = change(note);
	if (updated === undefined) return false;
	if (readFileSync(file, "utf8") !== note) throw new Error(`${path} changed during the edit`);
	writeAtomic(file, updated);
	return true;
}

function taskNote(vaultRoot: string, task: TaskRef): string {
	if (!agentDirs(vaultRoot).includes(task.source)) throw new Error(`unknown agent dir: ${task.source}`);
	return tasksPath(task.source);
}

export function appRequest(request: AppRequest, deps: AppHostDeps): unknown {
	const { vaultRoot } = deps;
	switch (request.type) {
		case "environments":
			return loadEnvironments(vaultRoot);
		case "recordIndex":
			return recordIndex(vaultRoot);
		case "repositoryPage":
			return repositoryPage(vaultRoot, request);
		case "removeTask":
			return editNote(vaultRoot, taskNote(vaultRoot, request.task), (note) => removeTask(note, request.task, parse, unwrapped));
		case "snoozeTask":
			return editNote(vaultRoot, taskNote(vaultRoot, request.task), (note) => snoozeTask(note, request.task, request.day, parse, unwrapped));
		case "markPrReviewed":
			if (!isCrackFile(request.path)) throw new Error(`not a the_cracks file: ${request.path}`);
			return editNote(vaultRoot, request.path, (note) => setMissedPrReviewed(note, request.pr, true, parse, unwrapped));
		case "findings":
			return findingsPanel(vaultRoot, request.ref);
		case "setFindingInclude":
		case "setFindingAction": {
			const edit = findingsEdit(vaultRoot, request);
			return Boolean(edit && editNote(vaultRoot, edit.path, edit.change)) && findingsPanel(vaultRoot, request.ref);
		}
		case "findingsCheck":
			return findingsCheck(vaultRoot, request);
		case "findingsCommit":
			return findingsCommit(vaultRoot, request);
		case "branchPanel":
			return branchPanel(vaultRoot, request.ref);
		case "setBranchTitle": {
			const edit = branchTitleEdit(vaultRoot, request);
			return editNote(vaultRoot, edit.path, edit.change) && branchPanel(vaultRoot, request.ref);
		}
		case "autoActions":
			return autoActionsPanel(vaultRoot);
		case "setAutoAction": {
			const { type: _, ...change } = request;
			const choices = autoActionsPanel(vaultRoot);
			return editNote(vaultRoot, DISPATCH_CONFIG_PATH, (text) => editAutoAction(text, change, choices)) && autoActionsPanel(vaultRoot);
		}
		case "logRenderFailure":
			return logRenderFailure(deps, request.mod, request.message);
		case "logStatusErrors":
			return logStatusErrors(deps);
		case "fork":
			return fork({ run: deps.run, query: spawnRun, ids: newIds, sleep: sleepSync }, request.terminal);
		case "resume":
			return resume({ run: deps.run, query: spawnRun, vaultRoot, environments: loadEnvironments(vaultRoot) }, request.terminal);
		default:
			throw new Error(`unknown app request: ${JSON.stringify(request)}`);
	}
}
