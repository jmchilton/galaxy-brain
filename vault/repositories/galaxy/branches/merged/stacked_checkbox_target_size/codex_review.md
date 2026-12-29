Run via gpt-6.3-astra at high effort.

# Codex review

Reviewed `7a37cb6d63d..263cf4f51cc` in two passes, both read-only with the GitHub connector off. Codex's command sandbox doesn't start on this machine, so it saw only what it was given. The first pass had the diff, both components, both groups, the global label styles and excerpts of every caller that names the components in its template. The second covered `FormDrilldownOption`, which picks the component dynamically, and the `FormElement` layout around `FormBoolean`; the first pass had missed both.

Codex found no fault in the rule itself or in putting it on the label: hand-written columns bypass the groups, and no caller shown defeats it.

## Acted on

Fixup commit `c01bb09f578`.

- **Compact filter checkbox sits below its caption** (`FilterMenuBoolean.vue`). Confirmed in the code. The row is `d-flex` with no cross-axis alignment, so the 16.3px caption stays at the top while the checkbox's centre moves to 12px. That puts the centres about 4px apart, up from about 2px. The history and workflow lists use this compact view. Added `align-items-center` to the row, in checkbox mode only.
- **The radio comment described a minimum as a limit** (`GRadio.vue`, both passes). Confirmed: a wrapped label is taller than 24px. The comment now gives the reason for `vertical-align: middle`: baseline alignment would grow the row.
- **"24px apart" could be read as a gap** (note in the first pass). Both comments now say "target centers".

## Not acted on

- **Joined button radios with no visible label are under 24px.** True from the CSS, but it predates this branch and no caller does it: all three `buttons` groups have visible labels. Labelled buttons are about 28px tall at `small` and 31px at the default size.
- **Switch moves down beside help text in workflow run forms** (`FormElement.vue`). Confirmed by calculation: the switch's centre goes from 1.2px above the first text line's centre to 1.8px below it. The error is 0.6px larger and in the other direction. Centring the row would misplace the switch beside multi-line help, so it stays as is. *Later:* the screenshots showed it, and the help text now has a small top margin instead.
- **The 24px value and its comment appear in both components.** One declaration each; a shared mixin would add more than it removes. Other components in the client also write 24px directly.

## Checks

- Vitest for `GCheckbox`, `GCheckboxGroup`, `GRadio`, `GRadioGroup` and `FilterMenu*`: 99 tests in 8 files pass. They run in jsdom and don't measure layout.
- Prettier and ESLint are clean on the three touched files.
- No browser check: the pixel values above are calculated from the CSS, not measured.

<details>
<summary>Codex's full review</summary>

### First pass: components, groups and callers

**P2 Joined radios without visible labels still have undersized adjacent targets** (`client/packages/ui/src/components/Form/GRadio.vue:144`, accessibility, certain)

The minimum excludes every .g-radio-button. Its input is absolutely positioned and clipped at lines 212–219, so a radio without a default slot has only padding and borders contributing to its intrinsic dimensions. GRadioGroup.vue removes the gap and overlaps adjacent borders by 1px in either orientation. This leaves a pre-existing target-size failure in a supported combination of modes. Button labels need sufficient minimum dimensions accounting for the overlap.

Failure scenario: Render a GRadioGroup with buttons and two slotted GRadio children with distinct values and aria-labels but no visible content. With the shown fallback spacing and a 16px root font, each label is approximately 18px wide and 10px tall. Centers are approximately 17px apart horizontally or 9px apart with stacked enabled. Neither orientation meets the spacing requirement. No supplied caller explicitly demonstrates this combination.

**P2 The Boolean filter checkbox sits lower than its external caption** (`client/src/components/Common/FilterMenuBoolean.vue:75`, layout, likely)

In checkbox mode the flex row contains a separate small caption and a div holding the unlabeled checkbox. The row has no cross-axis centering. Increasing the checkbox label to 24px moves the input center down while the caption's first line stays at the top of its stretched flex item. Adding align-items-center to this row would keep them aligned. The precise displacement depends on Bootstrap typography and any surrounding styles omitted from the excerpts.

Failure scenario: Render isCheckbox=true with a short, single-line placeholder. With standard Bootstrap 4 small text at 80% of the supplied 20.4px line height, the caption line is about 16.3px tall. Its center is about 8px from the top, while the checkbox center is at least 12px down. The new minimum increases the visible vertical offset.

**P3 The new comment incorrectly describes the minimum height as a ceiling** (`client/packages/ui/src/components/Form/GRadio.vue:143`, maintainability, certain)

The comment says the row is no taller than the radio's minimum height. min-height establishes a lower bound, and vertical-align: middle affects inline alignment only. It does not constrain row height or apply to a radio participating as a flex item in GRadioGroup.

Failure scenario: A stacked HistoryImport radio whose text wraps onto two 20.4px lines needs approximately 40.8px of height. The row correctly grows beyond 24px, contradicting the comment. Describe avoiding extra baseline space in inline use instead.

**Coverage notes**

1. The minimum works for ordinary checkboxes, switches and radios at all shown sizes, including unlabeled, multiline, disabled and forced-colors states, in stacked and wrapping groups. Joined radio buttons retain their existing sizing and have an unlabeled edge case. 2. Short rows and standalone controls can grow. The Boolean filter has a likely alignment regression. No material breakage is established in the other tables, toolbars, cards, menus or inline layouts. 3. No shown override defeats the minimum. GridColumnFilter adds padding, ThemeSelector and OnCompleteActions have tall content, and the grid, gap and margin overrides preserve spacing. 4. The repeated spacing rationale is sound for centered stacks, though specifying center-to-center spacing would be clearer. The radio height comment is incorrect. 5. The label is the appropriate location because standalone columns bypass groups. The identical 24px declaration and rationale are duplicated across components. A shared SCSS constant or mixin could consolidate them, but no existing equivalent is shown. 6. Unlabeled joined radio buttons remain undersized. No additional failing control can be established from the supplied excerpts. Review was static and limited to the supplied code. Full Bootstrap typography, theme tokens, table and card styles, omitted caller code and rendered browser geometry were unavailable. No browser or axe checks were run.

Files reviewed: `client/packages/ui/src/components/GCheckbox.vue`, `client/packages/ui/src/components/Form/GRadio.vue`, `client/packages/ui/src/components/GCheckboxGroup.vue`, `client/packages/ui/src/components/Form/GRadioGroup.vue`, `client/src/style/scss/overrides.scss`, `client/src/style/scss/ui.scss`, `client/src/style/scss/list-item.scss`, `client/src/components/Panels/Upload/shared/upload-table-shared.scss`, `client/packages/ui/src/components/GTable.vue`, `client/src/components/AnotherGalaxy/AnotherGalaxyPicker.vue`, `client/src/components/Collections/common/CollectionCreatorSourceOptions.vue`, `client/src/components/Collections/wizard/ConfigureFetchWorkbook.vue`, `client/src/components/Common/ExportIncludeOptions.vue`, `client/src/components/Common/FilterMenuBoolean.vue`, `client/src/components/Common/GCard.vue`, `client/src/components/Common/ListHeader.vue`, `client/src/components/Common/RDMDestinationSelector.vue`, `client/src/components/Dataset/DatasetCopy.vue`, `client/src/components/Dataset/DatasetPermissionsForm.vue`, `client/src/components/FileBrowser/RemoteFileBrowserContent.vue`, `client/src/components/Form/Elements/FormBoolean.vue`, `client/src/components/Form/Elements/FormCheck.vue`, `client/src/components/Form/Elements/FormData/FormData.vue`, `client/src/components/Form/Elements/FormDrilldown/FormDrilldown.vue`, `client/src/components/Form/Elements/FormOptionalText.vue`, `client/src/components/Form/Elements/FormRadio.vue`, `client/src/components/Grid/GridColumnFilter.vue`, `client/src/components/Grid/GridList.vue`, `client/src/components/History/Archiving/HistoryArchiveExportSelector.vue`, `client/src/components/History/HistoryOptions.vue`, `client/src/components/History/Modals/CopyModal.vue`, `client/src/components/HistoryImport.vue`, `client/src/components/Libraries/LibrariesList.vue`, `client/src/components/Libraries/LibraryFolder/TopToolbar/DirectoryDatasetPicker.vue`, `client/src/components/Libraries/LibraryFolder/TopToolbar/FolderTopBar.vue`, `client/src/components/Login/NewUserConfirmation.vue`, `client/src/components/Markdown/LabelSelector.vue`, `client/src/components/Markdown/MarkdownEditor.vue`, `client/src/components/Notifications/CompletionNotification.vue`, `client/src/components/Notifications/NotificationsList.vue`, `client/src/components/PageEditor/SectionPatchView.vue`, `client/src/components/PageEditor/SharingIndicator.vue`, `client/src/components/Panels/Upload/CollectionCreationConfig.vue`, `client/src/components/Panels/Upload/UploadMethodView.vue`, `client/src/components/Panels/Upload/UploadPanel.vue`, `client/src/components/Panels/Upload/methods/DataLibraryUpload.vue`, `client/src/components/Panels/Upload/methods/GalaxyLinkImport.vue`, `client/src/components/Panels/Upload/methods/RemoteFilesUpload.vue`, `client/src/components/Panels/Upload/shared/UploadTableOptionsCell.vue`, `client/src/components/Panels/Upload/shared/UploadTableOptionsHeader.vue`, `client/src/components/Register/RegisterForm.vue`, `client/src/components/Sharing/Embeds/PageEmbed.vue`, `client/src/components/Sharing/Embeds/VisualizationEmbed.vue`, `client/src/components/Sharing/Embeds/WorkflowEmbed.vue`, `client/src/components/Sharing/SharingPage.vue`, `client/src/components/Toolshed/Index.vue`, `client/src/components/Toolshed/RepositoryDetails/InstallationSettings.vue`, `client/src/components/User/DiskUsage/Management/Cleanup/ReviewCleanupDialog.vue`, `client/src/components/User/ExternalIdentities/ExternalLogin.vue`, `client/src/components/User/Notifications/NotificationsCategorySettings.vue`, `client/src/components/User/Notifications/NotificationsChannelSettings.vue`, `client/src/components/User/ThemeSelector.vue`, `client/src/components/Workflow/Editor/Forms/FormColumnDefinition.vue`, `client/src/components/Workflow/Editor/Forms/FormSubworkflowVersion.vue`, `client/src/components/Workflow/Editor/NodeInspector.vue`, `client/src/components/Workflow/Run/OnCompleteActions.vue`, `client/src/components/Workflow/Run/WorkflowRunFormSimple.vue`, `client/src/components/admin/Dependencies/ContainerIndex.vue`, `client/src/components/admin/Dependencies/ResolutionIndex.vue`, `client/src/components/admin/Dependencies/UnusedIndex.vue`, `client/src/components/admin/GroupForm.vue`, `client/src/components/admin/JobLock.vue`, `client/src/components/admin/JobsList.vue`, `client/src/components/admin/Notifications/BroadcastForm.vue`, `lib/tool_shed/webapp/frontend/src/components/pages/ComponentsShowcase.vue`.

### Second pass: drilldown options and FormElement

**P2 Workflow switches move down relative to adjacent help text** (`client/src/components/Form/FormElement.vue:380`, alignment, likely)

The workflow boolean wrapper uses align-items-start when nonMdHelp is present. FormBoolean then omits its label, leaving an 18px switch track centered inside the newly enlarged 24px checkbox root. The help span remains pinned to the top, so the track moves down 3px while the text stays in place. The horizontal spacing utilities do not compensate for this change. This assumes the omitted form and wrapper styles do not override the shown alignment.

Failure scenario: Render a workflow boolean with single-line nonMdHelp at the supplied default typography. Previously the switch center was 9px from the row top and the text line center was 10.2px. After the change the switch center is 12px from the top, placing it 1.8px below the text line center. The same shift occurs beside the first line of multiline help.

**P3 The new comment incorrectly describes the minimum height as an upper bound** (`client/packages/ui/src/components/Form/GRadio.vue:143`, maintainability, certain)

The comment says the row is no taller than the radio's minimum height. The inline-flex label has min-height: 24px and no maximum height. Its slot content can increase its height, and vertical-align: middle does not cap the surrounding line box.

Failure scenario: A single-select drilldown option whose name wraps onto two lines at the default 20.4px line height produces a label approximately 40.8px tall, contradicting the comment's stated maximum of 24px.

**Coverage notes**

Drilldown checkboxes, single-select radios and Select All grow from approximately 20.4px to at least 24px. The recursive block layout preserves vertical spacing. Carets remain middle-aligned and indentation is unchanged. Horizontal spacing between a branch button and its input is unchanged. FormBoolean switches with Yes/No grow from approximately 20.4px to 24px, and unlabelled switches from 18px to 24px. Their tracks remain 18px high. Inline switch rows can be taller because switches retain baseline alignment. Workflow help stays top-aligned, producing the offset described below. The BaseComponents wrappers, imported form styles, global overrides and actual browser layout are unavailable, so these conclusions assume the wrappers use the supplied shared components without conflicting styles. No axe run was possible. The identical 24px declaration and explanatory comment are duplicated across both controls. No existing shared target-size helper is shown.

Files reviewed: `client/packages/ui/src/components/GCheckbox.vue`, `client/packages/ui/src/components/Form/GRadio.vue`, `client/packages/ui/src/components/GButton.vue`, `client/src/components/Form/Elements/FormDrilldown/FormDrilldownOption.vue`, `client/src/components/Form/Elements/FormDrilldown/FormDrilldownList.vue`, `client/src/components/Form/Elements/FormDrilldown/FormDrilldown.vue`, `client/src/components/Form/Elements/FormBoolean.vue`, `client/src/components/Form/FormElement.vue`.

</details>
