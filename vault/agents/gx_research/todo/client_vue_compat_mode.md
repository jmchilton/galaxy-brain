# Component - Client Vue Compat Mode

How the Galaxy client runs on Vue 3 under `@vue/compat`, per supported line: `release_26.2` (global `MODE: 2`) and `dev` (global `MODE: 3`, with `legacy-libraries.js` and `legacy-bootstrap-vue` putting the Vue 2 libraries back on MODE 2). Cover `client/src/compat-config.js` and the template compiler's `compatConfig` in the Vite config, per-component `compatConfig` opt-ins and how compat picks between a component's own config and the global one, and the flags that change behavior at a component boundary (`INSTANCE_LISTENERS`, `attrs`, `v-model`, async component detection, `Vue.extend` components), especially for third-party Vue 3 components such as vue-fontawesome, vue-router, vue-multiselect, ag-grid and lucide icons. Say how vitest shares the same config, what VTU stubs lose, and what differs when backporting or merging forward a client fix. Leave out the Bootstrap-Vue replacement components (see `Component - Galaxy UI Buttons and Tooltips`) and Vue 3 migration history that no longer affects code.

## Why

No research note covers compat mode, and `projects/architecture/topics/client.md` still describes a Vue 2 client tested with Jest. The same component can behave differently on `release_26.2` and `dev`, and silent failures such as dropped listeners are only explained in code comments and scattered branch debriefs.

## Requested by

- vault/repositories/galaxy/branches/active/backport_24113_icon_listeners_26_2: why listeners on `FontAwesomeIcon` are lost on 26.2's MODE 2, what a per-component MODE 3 opt-in changes, and how dev's config differs for the merge forward.
