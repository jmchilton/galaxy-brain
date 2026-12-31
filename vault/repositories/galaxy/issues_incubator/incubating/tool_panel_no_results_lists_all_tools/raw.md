# Tool panel: no matches shows "No results found" above the full toolbox

Found 2026-12-30 while writing E2E tests on branch `selenium_tool_form_tests` (dev at `e5a2d71a4f2`). Seen in a browser under Playwright and Selenium; screenshot of the state was taken by a failing test run and is not kept.

## Steps

1. Log in, favorite one tool, and click the star at the top of the tool panel. The search box shows `#favorites` and the panel lists that tool.
2. Remove the favorite (the star on the tool form or in the panel).

Actual: the panel shows the warning "No results found" and, under it, every tool section as if no filter were set. The search box still says `#favorites`.
The same happens with the filter on and no favorites to begin with, and reading the code it applies to any search without matches in the default panel view.

## Why

`client/src/components/Panels/ToolBox.vue`, computed `localPanel`: with no results it returns `{}` only for the "My panel" view (`props.favoritesDefault`) and otherwise falls through to `localSectionsById`, the full panel.

## Question

This may be intended ("nothing matched, here is everything"). It reads oddly for the favorites filter: "show my favorites" ends up showing all tools. Design question for whoever owns the panel: an empty list with the alert, or a favorites-specific empty state such as the one "My panel" has.

No E2E test pins either behavior. `test_unfavorite_tool_from_tool_form` on the branch keeps a second favorite so it never reaches this state.

## Related, smaller

Every favorite star shares the DOM id `favorite-tool`: the tool form's star and each star in the panel (`useToolsListCardActions.ts` sets `id: "favorite-tool"` and `ToolFavoriteButton.vue` uses it as the element id). With the panel filtered to favorites there are as many elements with that id as favorites, plus the form's. Duplicate ids are invalid HTML and make `#favorite-tool` ambiguous; the branch scopes its selector to the form's button group to get around it.
