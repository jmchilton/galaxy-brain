# Galaxy Brain Index

*145 notes. Auto-generated — run `make index` to refresh.*

## Plans

- [[Plan - ChatGXY Notebook Convergence]] — Converge PR 22096's docked ChatGXY and history_pages PageChatPanel into one Analysis-level chat surface; notebooks become a router context
- [[Plan - Chat Context and Docked Panel Tests]] — API + Selenium coverage for GalaxyAI docked panel, interface context attachment, and @mention entity context, on the PR 22070 static backend
- [[TOOL_FORM_POPULATE_REFACTOR]] — Extract tool-form-building from Tool.to_json into ToolFormBuilder with Pydantic envelope models; regression gate is a declarative YAML expectation suite.
- [[Plan - Workflow Extraction Vue Conversion]] — Convert the last non-data-display Mako template (workflow extraction) to Vue + FastAPI; tracks issue #17506.
- [[Plan - Workflow Extraction Vue Conversion - API]] — API design spec for replacing the legacy Mako workflow extraction UI with a typed FastAPI endpoint and Vue frontend.

## Projects

- [[collection_semantics]] — Project formalizing Galaxy collection semantics and their documentation.
- [[compare_runs]] — One table of past runs for a workflow step, a workflow's outputs, or a tool, with inputs, outputs, parameters, version and reuse side by side.
- [[cwl]] — Project tracking CWL implementation in Galaxy: conformance tests, conditionals, packing, tool loading.
- [[ga4gh_wes_tes]] — Running real IWC workflows through Galaxy's GA4GH WES API with Pulsar and TES backends, and what these APIs cost compared to Galaxy's own APIs.
- [[architecture]] — Mirrored view of the galaxy-architecture repo — training topics rendered as vault-readable markdown.
- [[galaxy_field_guides]] — Agent-powered tutorials and how-tos for Galaxy, on an Astro site developed independently and designed to move into galaxy-hub.
- [[wes_tesp_api]] — How to configure, run and operate Galaxy WES jobs on tesp-api through the Pulsar TES runner, what was hardened, and what is still open.
- [[history_markdown]] — Project implementing history-attached markdown pages in Galaxy's client and API.
- [[invocation_graph_embedded_outputs]] — Outputs inside the invocation graph: hover previews, embedded workflow-output nodes, steps shown as a preferred output.
- [[modules]] — Project for translating nf-core modules into maintainable Galaxy tool wrappers.
- [[wf_refactor_persistence]] — Persisted undo/redo and workflow CHANGELOG by bridging frontend actions to the backend refactor API (#9166, #21113).
- [[playwright]] — Recover PR #21199's core, upstream galaxy_ui_driver's fixes with E2E coverage, and finish gxui; the Selenium-to-Playwright migration is done (#24020).
- [[usecases]] — Galaxy Notebooks paper use cases: UC1–UC3 worked with extracted workflows; UC4–UC7 newly seeded as interview inputs from an IWC review.
- [[toolshed]] — Ongoing Tool Shed maintenance, API modernization, dead-code cleanup, and feature work.
- [[shed_reviews]] — Conveying IUC-like review authority to non-IUC Tool Shed repositories, and publishing the gates an agentic tool-maturation pipeline passes
- [[url_abstraction_hardening]] — Align Galaxy's shared URL check with how its HTTP clients read URLs, and check every redirect hop, per release.
- [[workflow_applications]] — Project tracking work on Galaxy workflow applications.
- [[workflow_backlog]] — Running log of Galaxy workflow backlog issues, each line pairing an issue with its PR and the next action needed
- [[workflow_semantics]] — Formalizing Galaxy workflow evaluation semantics into a CI-validated documentation artifact, per issue #22200.
- [[workflow_state]] — Workflow validation infrastructure: pre-execution parameter typing, format2 usability, VS Code tooling, tool search overhaul.

## Papers

- [[gxwf]] — Paper workspace for Format 2 (Galaxy's writable workflow format), gxformat2 library, and gxwf schema-aware validation/CLI/browser/VS Code authoring stack.
- [[galaxy-notebooks]] — Paper workspace for Galaxy Notebooks as reproducible analysis communication and notebook-driven workflow extraction.
- [[foundry]] — Paper workspace for Foundry as a provenance-bearing knowledge-to-skill compiler for Galaxy workflow authoring agents.

## Research

### Components

- [[Component - Auto Pairing]] — Automatic forward/reverse read pairing: parallel frontend/backend implementations validated against shared YAML spec
- [[Component - Agents ChatGXY Persistence]] — ChatGXY persistence model, API flow, and frontend state management for chat conversations
- [[Component - Collection Tool Execution Semantics]] — Collection types (list, paired, record), mapping semantics, linked vs cross-product multiple inputs, element identifier flow
- [[Component - Tool XML Collection Commands]] — DatasetCollectionWrapper objects in Cheetah command templates, paired/list iteration access
- [[Component - Collections in Tool XML Tests]] — Test syntax for collections: nested 'collection' tags with type, elements, fields for records and paired variants
- [[Component - Invocation Graph View]] — Readonly workflow-editor canvas overlaying live job state on invocation steps, plus its step card, search, polling and the generic GraphView alternative
- [[Component - API Tests Tools]] — Tool API testing split: ~3500 lines legacy unittest tests + ~775 lines modern fluent pytest with input parametrization
- [[Component - Collection Adapters]] — Ephemeral wrappers promoting datasets/pairs to collections at tool runtime (PromoteDatasetToCollection family)
- [[Component - CORS Handling]] — Five CORS mechanisms — global origin-validated middleware, per-route reflected-origin landings, OPTIONS catch-all, legacy WSGI path, display-app proxy
- [[Component - CWL Ephemeral Collections]] — Lightweight non-persisted collections created during CWL execution for MultipleInputFeatureRequirement merge strategies
- [[Component - CWL Workflow State]] — CWL workflow import to persistence to execution: parsed via WorkflowProxy, state encoded/decoded, tool_inputs dict
- [[Component - Dataset and Collection Access Checks]] — Which helper decides read access to datasets, HDAs, LDDAs, HDCAs, collection elements and jobs, how they agree, and which ones batch
- [[Component - Collection Creation API]] — Two-path collection creation: direct POST with element identifiers or fetch API uploading new data atomically
- [[Component - Dataset Display]] — Catalog of the eight ways the UI renders dataset contents, from datatype display_data and viz plugins to display apps, peek and Markdown embeds
- [[Component - Deployment Tests]] — Running API and Selenium suites against usegalaxy servers via GALAXY_TEST_EXTERNAL, requirement markers, and a manual GH workflow
- [[Component - DRS Support]] — Client and server for GA4GH DRS URIs — file-source plugin, identifiers.org compact-identifier resolution, OIDC bearer token attachment
- [[Component - Dynamic Tool Manager and Toolbox Lifecycle]] — How DynamicToolManager creates, commits and deactivates dynamic tool rows, and when the toolbox caches them or loads them lazily by uuid
- [[Component - Agents Backend]] — Multi-agent AI framework with pydantic-ai, five specialized agents, registry pattern, and async execution
- [[Component - Agents UX]] — Four agent UX surfaces: ChatGXY full-page chat, GalaxyWizard error widget, tool generator, Jupyternaut proxy
- [[Component - Backend Dependency Management]] — Python deps via uv: pyproject.toml, uv.lock, pinned-*.txt files, conditional dependency resolver, weekly updates
- [[Component - Backend Logging Architecture]] — Python logging with custom TRACE level, dictConfig defaults, app stack filters, Sentry/Fluentd, Gravity support
- [[Component - Data Fetch]] — Import pipeline from URLs/paste/files/FTP via /api/tools/fetch wrapping __DATA_FETCH__ tool producing HDAs or HDCAs
- [[Component - Collection API]] — Full collection API surface: POST/GET/PUT/DELETE endpoints, DatasetCollectionsService, fuzzy drill-down, export
- [[Component - Collection Models]] — Core model classes: DatasetCollection, DatasetCollectionElement, HDCA/LDCA instances, implicit collections from mapping
- [[Component - UI Error Handling]] — Backend MessageException serialization to JSON and frontend parsing via simple-error.ts
- [[Component - Implicit Dataset Conversion]] — Transparent datatype conversion via ImplicitlyConvertedDatasetAssociation, target-history resolution, and every caller
- [[Component - Markdown Visualizations]] — Five fenced block types for galaxy directives, Vega charts, visualizations, Vitessce dashboards
- [[Component - Workflow Extraction Models]] — ORM model relationships for reconstructing workflows from history via dataset ancestry
- [[Component - Galaxy Pulsar Runner Code Sharing]] — Four code-sharing channels between Galaxy and Pulsar, a manually synced util mirror with 20 of 23 files drifted, and stringly-typed job status mapping
- [[Component - E2E Tests Smart Components]] — Component system: navigation.yml, Component tree, SmartComponent/SmartTarget wrappers, parameterized selectors
- [[Component - Tool Shed Search and Indexing]] — Tool Shed's Whoosh repo/tool search and partial GA4GH TRS v2, indexed from hg-walked metadata with no auto-refresh on upload
- [[Component - Tool State Dynamic Models]] — Pydantic dynamic models for validating tool parameter state across 12 representations
- [[Component - Tool Testing Infrastructure]] — Framework for parsing, loading, executing tests in XML/YAML tool files via planemo
- [[Component - Tool Install YAML]] — Declarative Tool Shed install-request YAML consumed by ephemeris shed-tools, ansible-galaxy-tools, and usegalaxy-tools; manifest-vs-lockfile curation
- [[Component - Galaxy UI Buttons and Tooltips]] — GButton, GLink, GTooltip and the v-g-tooltip directive - disabled rendering, title vs tooltip vs disabled-title, and how E2E helpers see each tooltip
- [[Component - Window Manager]] — Floating window system using WinBox.js, intercepting router.push to render iframe overlays
- [[Component - Workflow API]] — REST API for workflow CRUD, execution, invocation monitoring via FastAPI controllers
- [[Component - Galaxy Workflow Expression Context]] — CWL-based workflow expressions evaluated as JavaScript with $job, $self, $runtime variables
- [[Component - Workflow Format Differences]] — Native .ga vs Format2 .gxwf.yml serialization, machine vs human-authored designs and structural trade-offs
- [[Component - Workflow Import]] — HTTP to database stack for workflow import, including embedded tool creation, session ordering and commit points
- [[Component - Workflow Format (.ga)]] — Galaxy JSON workflow format, steps/connections/comments/metadata, canonical serialization
- [[Component - Workflow Refactoring API]] — PUT endpoint for refactoring workflows, routes through service layer with validation
- [[Component - Workflow Testing]] — YAML declarative and Python procedural testing frameworks for workflow execution validation
- [[Component - Worktree Bootstrapping]] — Backend Python and frontend Node.js dependency setup, configuration, and dev server bootstrap
- [[Component - Format2 Workflows (gxformat2)]] — YAML format2 workflow parsing, detection via class=GalaxyWorkflow, conversion pipeline to native JSON
- [[Component - gxformat2 Parsing and Syntax]] — Format2 YAML detection, conversion pipeline to Galaxy JSON before import processing
- [[Component - History Panel Selection and Collection Builders]] — How the history panel owns item selection and hands it to the Build Dataset List modal and the Auto/Advanced Build List wizard, and when selection resets
- [[Component - Job Completion Lifecycle]] — How MinimalJobWrapper.finish() commits outputs, metrics and the terminal job state, then wakes collections, schedulers and Celery
- [[Component - Jobs API and Job Cache]] — Job read path (index_query, response models, inputs/outputs/parameters_display) and job cache reuse (JobSearch, copied_from_job_id)
- [[Component - Object Store Cache and Direct Access]] — How caching object stores serve bytes via cache pull, tee streaming and presigned redirects, plus shards, eviction and nested dispatch
- [[Component - Post Job Actions]] — Declarative post-processing operations on job outputs, transformations without explicit tools
- [[Component - Private Object Stores]] — Storage-layer private flag vs permission-layer private roles, and why user-defined stores are private only by report
- [[Component - Pulsar Input Staging]] — How Pulsar job files move between Galaxy and Pulsar: path rewrites, file actions, FileStager, the job files API, job_key, and the shared-disk assumption
- [[Component - Collections - Sample Sheets Backend]] — Tabular metadata per collection element: column_definitions, columns row on elements, typed validation, cross-refs
- [[Component - Collections - Paired or Unpaired]] — Discriminated union type of 1 or 2 elements with asymmetric subtyping where paired IS-A paired_or_unpaired
- [[Component - Collections - Records]] — Heterogeneous fixed-shape collection: CWL-derived `fields` schema of named typed slots; no implicit mapping
- [[Component - Tool Citations and External Metadata Fetch]] — Tool citations from XML parse to DOI-resolved BibTeX display, the bio.tools EDAM lookup, their beaker caches, config, consumers and tests
- [[Component - Tool Data Tables]] — How ToolDataTableManager orders config sources, resolves .loc files, merges same-named tables and propagates reloads across Galaxy processes
- [[Component - Tool Linters]] — Galaxy's tool lint framework, Linter discovery and its pitfalls, profile-gated linters, and the output-reference resolver shared with runtime
- [[Component - Tool Profile Versions and Upgrade Advisor]] — Catalog of tool profile gates with advisor and linter coverage, and how the galaxy-tool-upgrade-advisor works and where it is broken
- [[Component - Tool Shed Data Model]] — Shed-side SQLAlchemy schema — 14 tables, hg-keyed RepositoryMetadata over a denormalized JSON blob, dead flags, two-revision alembic history
- [[Component - User Disk Usage Accounting]] — How Galaxy charges, frees and recalculates per-user and per-quota-source disk usage, and the open #24511 rework of it
- [[Component - User Password Management]] — PBKDF2 storage, 24-hour reset tokens, five password entry flows, and the legacy controllers behind them
- [[Component - Workflow Comments]] — Visual annotation system for workflows, text/markdown/frames/freehand without execution impact
- [[Component - Workflow Editor Terminal Tests]] — Unit tests for editor terminal connection rules, datatype/collection compatibility validation
- [[Component - Workflow Editor Terminals]] — Terminal connection logic, compatibility checking, map-over propagation, plain class instances
- [[Component - Workflow Extraction]] — Extract history to workflow via Mako UI, traces jobs/datasets back to reconstruct graph
- [[Component - Workflow Invocation Models]] — Invocation-side ORM tables, their keys and indexes, and how the element, collection and step_details views key inputs and outputs
- [[Component - Invocation Report to Pages]] — Pipeline for converting invocation reports to Pages with encoded ID transformation and markdown
- [[Component - E2E Tests - Writing]] — Layered test infrastructure: SeleniumTestCase, NavigatesGalaxy helpers, smart component system, Selenium/Playwright
- [[Component - API Tests]] — API test plumbing: ApiTestCase base class, populators, fixtures, decorators, assertions, user context switching
- [[Component - YAML Tool Parser and Authoring Model Boundary]] — Every site that builds the YAML tool parser from a dict, which Pydantic model and model_dump policy gates each, the user-tool trust gate, and YAML dialects
- [[Component - YAML Tool Runtime]] — YAML tool runtime converts tool state to CWL-style inputs with validated JobInternalToolState

### Pull Requests

- [[PR 16612 - Workflow Comments]] — Workflow Comments feature supports text, markdown, frames, and freehand drawing annotations
- [[PR 17413 - Invocation Graph View]] — Invocation graph view reuses workflow editor DAG in read-only mode overlaying job states
- [[PR 18524 - Add Tool-Centric APIs to Tool Shed 2.0]] — Tool Shed 2.0 APIs expose parsed tool metadata and parameter schemas for external tooling without Galaxy internals
- [[PR 18641 - Parameter Model Improvements Research]] — Extended parameter models with drill_down, data_column, conditional_select types and improved validation
- [[PR 18758 - Tool Execution Typing and Decomposition]] — Adds type aliases documenting tool state lifecycle through execution from request to job completion
- [[PR 19377 - Collection Types and Wizard UI]] — Paired_or_unpaired and record collection types plus collection adapters enable flexible tool input matching
- [[PR 20390 - Workflow Graph Search]] — Workflow editor search panel finds steps, inputs, outputs, comments with fuzzy matching and canvas highlight
- [[PR 20936 - Resource Requirements via TPV]] — Tool resource requirements forwarded to TPV for job destination routing and scheduling decisions
- [[PR 21335 - GA4GH WES API]] — GA4GH WES API exposing Galaxy workflow runs with gxworkflow URI loading state mapping and keyset pagination
- [[PR 21434 - AI Agent Framework and ChatGXY]] — Pydantic-ai multi-agent framework with router, error analysis, custom tool, orchestrator agents
- [[PR 21463 - Jupyternaut Adapter for JupyterLite]] — OpenAI Chat Completions endpoint supports Jupyternaut AI assistant in JupyterLite visualizations
- [[PR 21692 - Standardize Agent API Schemas]] — Standardizes agent response metadata, typing, validates suggestions, removes deprecated endpoints
- [[PR 21706 - Data Analysis Agent Integration]] — Integrates data analysis agent with DSPy generating Python code executed in browser via Pyodide
- [[PR 21828 - YAML Tool Hardening and Tool State]] — Typed Pydantic collection runtime models, Job.tool_state column, YAML test case JSON validation, collection inputs for YAML tools
- [[PR 21842 - Tool Execution Migrated to api jobs]] — Tool form submits via POST /api/jobs with client-side flat-to-nested state, polls tool_requests until terminal
- [[PR 21932 - History Graph API]] — GET /api/histories/{id}/graph returns bounded provenance DAG over HDAs HDCAs tool_requests
- [[PR 21935 - Workflow Extraction Vue Conversion]] — Mako to Vue conversion of workflow extraction UI with new HID-keyed FastAPI extraction summary and extract workflow endpoints replacing legacy controller
- [[PR 21942 - Shared Agent Operations and MCP Server]] — Shared AgentOperationsManager wraps Galaxy services for HistoryAgent and an in-process FastMCP server mounted at /api/mcp
- [[PR 22070 - Static YAML Agent Backend for Deterministic Testing]] — Static YAML agent backend replaces mocked tests with deterministic API and Selenium coverage; drive-by detect_errors.xml fix
- [[PR 22692 - LLM Eval Harness for Agents]] — Real-LLM eval harness scores Galaxy agents across models with baseline diffing plus router file-source awareness via fast-path and MCP tools
- [[PR 22706 - Workflow Extraction by IDs]] — ID-based workflow extraction endpoint selecting implicit collection jobs by encoded id instead of HID inference for map-over steps
- [[PR 4830 - Workflow Resource Parameters]] — Administrators define workflow-level resource parameters users set when invoking workflows for scheduling
- [[PR 5378 - Tool Resource Requirements]] — Tools declare resource requirements like cores and memory modeled after CWL ResourceRequirement
- [[PR 22615 - UserToolSource Pydantic Semantic Validation]] — Pushes id pattern, blank-field, citation DOI/BibTeX, input-ref, and output-claim checks onto UserToolSource pydantic validators benefiting agent and API
- [[PR 19305 - Implement Sample Sheets]] — Sample sheets attach typed columnar metadata to dataset collection elements for bioinformatics workflows
- [[PR 20935 - Tool Request API]] — Asynchronous job submission via POST /api/jobs with Pydantic-validated state transformations
- [[PR 19434 - User Defined Tools]] — Users create YAML tools via UI with sandboxed JavaScript expressions and required containerization

### Issues

- [[Issue 17506 - Convert Workflow Extraction Interface to Vue]] — Convert build_from_current_history mako to FastAPI and Vue, extract directly to editor

### Dependencies

- [[Dependency - CWL Conformance Tests]] — CWL conformance test suite infrastructure for spec compliance validation across v1.0, v1.1, v1.2
- [[Dependency - cwl-utils]] — CWL document parser and transformer with autogenerated dataclasses for v1.0, v1.1, v1.2
- [[Dependency - Collection Graphviz]] — Graphviz diagram generator for Galaxy dataset collection hierarchies with nested box layout
- [[Dependency - gxformat2]] — Bidirectional conversion between native .ga and Format2 YAML with linting and visualization
- [[Dependency - Pydantic Discriminated Unions]] — Pydantic 2.x discriminated unions route validation by field tags instead of sequential checks
- [[Dependency - Pydantic Dynamic Models]] — Pydantic create_model API dynamically builds BaseModel subclasses with field definitions
- [[Dependency - Planemo - Workflow Tests - Collection Inputs]] — Workflow test collection inputs using CWL list, explicit class, and nested collection syntaxes

### Design Problems

- [[Problem - basic.py Parameter Hierarchy]] — Structural dossier on basic.py: parser fused with codec, isinstance dispatch, god-class data params, parallel Pydantic schism, hidden HistoryItemRef ADT
- [[Workflow Extraction Multiple Histories]] — ID-based extraction removes single-history limitation, fixes cross-history copied dataset problems
- [[Problem - Workflow Test Collection Inputs]] — Framework test collections populated via fetch API dispatches on type, supports nested structures
- [[Problem - YAML Tool Post-Hoc State Divergence]] — Rerun, job display, export, workflow extract read legacy JobParameter rows via basic.py, not Job.tool_state — no YAML tool tests prove they agree

### Design Specs

- [[Component - Tool State Specification]] — YAML-driven test suite validating 12 tool state representations, each form context-specific
- [[Component - User-Defined Tools]] — Synthesis of the User-Defined Tools initiative — YAML tool format, sandboxed expressions, typed tool state, schema hardening, post-hoc divergence.
- [[Component - User-Defined Tool Source Validation]] — Validation of the YAML tool source — UserToolSource Pydantic schema, narrow YAML input models, ToolSourceSchema.json, MCP authoring surface.

### Issue Roundups

- [[Workflow Extraction Issues]] — Workflow extraction has open issues with copied datasets, connection loss, interface needs Vue conversion

## Maps of Content

- [[JOHNS_TASKS]] — Running personal task list of Galaxy dev work threads tracked by date with checkboxes
