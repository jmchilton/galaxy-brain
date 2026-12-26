```yaml
documents:
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: GButton, v-g-tooltip and title behavior for the new icon-only buttons, including accessible names and E2E selectors; verified on dev, so check details against 26.2.
    load_when: Reviewing the button changes, writing selectors, or checking tooltips in the browser.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Playwright-only and Selenium-only markers, and the file chooser versus send_keys patterns a test that clicks the workbook upload icon has to choose between.
    load_when: Writing the new workbook upload icon test as a browser test.
  - path: vault/repositories/galaxy/branches/merged/workbook_import/pr_description.md
    why: Added the workbook browser tests and selectors; explains the wizard's two hidden file inputs, one behind the header icon and one behind the step 3 card.
    load_when: Writing the new workbook upload icon test.
  - path: vault/projects/galaxy_field_guides/guides/workbook-import/OUTLINE.md
    why: User steps through the Rule Based Data Import wizard to the header upload icon, and notes on which formats click and drop accept.
    load_when: Checking the workbook icon in a real browser.
  - path: vault/agents/gx_reviews/the_cracks/2026-11-17.md
    why: Records the dev PR series (#24774 and followers) that moves compat from MODE 2 to MODE 3, the reason dev's compat-config.js differs from 26.2's.
    load_when: Resolving or describing the merge-forward conflicts to dev.
research_requests:
  - vault/agents/gx_research/todo/client_vue_compat_mode.md
```
