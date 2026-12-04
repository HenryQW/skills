---
name: motion-continuity
description: Audit and improve interface motion continuity. Use for shared-element transitions, navigation, panel expansion, selection movement, and layout changes.
---

Audit motion continuity in the requested screen, flow, or component. If the user gives no scope, audit the current application's existing interface. Preserve the function, content, layout, and resting appearance of each state. Change only how the interface moves between states. A user should be able to follow the element they acted on into its new position and back.

## First response: audit and stop

Inspect the real entry points for pages, routes, panels, drawers, dialogs, menus, and lists in scope. Trace each relevant action to its destination and back. Identify the frameworks and versions, existing transitions, durations, easing curves, spring parameters, reduced-motion handling, and supported input methods. Report the findings in a few sentences with source references. Distinguish behavior observed at runtime from behavior inferred from code.

Rank up to ten opportunities. Prioritize frequent actions that make users lose their place and need few code changes. Label estimates when usage data is unavailable. Use one row per opportunity with these columns:

| Item | Location, platform, and trigger | Current behavior | Pattern letter and shared element | Movement path, duration, and curve | Value and reason | Files affected and risk |
| --- | --- | --- | --- | --- | --- | --- |

Include only actions that exist in the product. Ask the user which item numbers to implement, then stop. The first response is read-only.

## After selection: confirm one item at a time

For the first selected item, explain how the platform will preserve the shared element, interrupt motion, restore focus, and honor reduced motion. List the files you expect to change. Wait for explicit confirmation before editing. Implement and verify that item, list the files actually changed, then present the next selected item for confirmation.

Use existing components, design tokens, layout, and dependencies. Ask before adding a third-party dependency or changing routing architecture. Do not add demo scenes, device frames, backdrops for presentation, fake data, or fonts. Keep both resting states intact. If a pattern assumes an element or a resting state the product lacks, omit that part and state the limitation.

## Pattern reference

| Letter | Action | Element and path |
| --- | --- | --- |
| a | Page navigation | Carry the row title into the page title and its image into the header. Move the previous title into the Back control. On scroll, collapse the large title into the center of the toolbar control row. Reverse the path on return. |
| b | Card expansion | Expand the card outline, corners, and image into the detail view or dialog. Scale the same line of title text. Reveal details after most of the expansion. On close or downward dismissal, return to the same card. |
| c | Compact bar expansion | Expand the mini player, chat button, transfer indicator, or notification bar into an opaque panel. Move its artwork, title, and primary action with it. Scale the underlying page to 0.94 and dim it by 30%. On desktop, keep motion inside the affected pane. |
| d | Search and filtering | Move the search field into the toolbar as the page title exits and Cancel slides in. Move matching items from their current positions into the results. Fade out other items. Apply the same principle to a desktop command palette. |
| e | Summary expansion | Expand a data card into a chart, a progress ring into a report, or a thumbnail into a gallery. Transform the existing line, bars, or image. Move the label into the title position and scale the number proportionally. Preserve the graphic through the transition. |
| f | Control opens a panel | Expand the menu or picker from the triggering corner. After most of the expansion, fade in entries 25 ms apart. Move the highlight with the pointer or finger. On insertion, deletion, or movement, slide neighbors to make room. |
| g | Tab or sidebar selection | Move one shared selection capsule. Lead with its front edge and let its trailing edge catch up. Reduce its height by about 15% at maximum stretch, then restore it. Move adjacent items as labels collapse or expand. Bring content in from the selected side. |
| h | Layout changes | Track each item between old and new positions during sort, reorder, insert, delete, expand, collapse, or grid/list changes. For a row wrap, exit at the end of one row and enter at the start of the next. Avoid diagonals across the grid. |

## Motion and input

- Reuse one element or match it by stable identity through the framework. Measure the actual start and end bounds. Interpolate translation and scale with transforms. Avoid animating layout properties such as width, height, top, or margin. Scale the title itself without crossfading duplicate text.
- Fade source-only content out within the first 25% to 35% of progress. Begin revealing destination-only content after 45% to 55% of travel. Use the later reveal specified for card details and menu entries. Keep expanding panels opaque. Draw moving elements above their neighbors, then restore normal stacking. Interpolate corner radii along the product curve. Keep nested corners concentric and padding even.
- For expansion and collapse, use `cubic-bezier(.32, .72, 0, 1)` or the product's existing spring. On phones, allow 450 to 700 ms for full-screen expansion, 350 to 500 ms for menus and drawers, and 400 to 450 ms for selection capsules. On desktop, use two thirds of the phone duration. Shorten keyboard-triggered transitions further. Use ease-in-out for movement within a screen and stagger list items by 20 to 50 ms.
- Track finger or pointer drags one-to-one. Scale a dragged card to 0.82. On release, carry the release velocity toward the nearer endpoint. A new action takes over from the current frame. Keep input enabled throughout.
- On phones, connect edge-swipe Back, downward dismissal, and the corresponding buttons to the same transition. Respect safe areas on every frame.
- On desktop, use smaller movements. Grow a row or card into its pane or dialog. Keep window scale fixed. Keep hit targets at their original locations during motion so repeated clicks still land. Hover must preserve layout. In split views, animate only the changing pane. Window resizing and responsive breakpoint changes are immediate.
- With system reduced motion enabled, remove translation and scaling. Use a state change with an approximately 150 ms fade. Move focus to the destination title or first control on open. Restore focus to the trigger on close. Preserve screen reader announcements.

## Platform choices

Check installed versions and runtime support before choosing an interface.

| Platform | Implementation |
| --- | --- |
| Web | Prefer the View Transitions API where supported. Match elements with `view-transition-name`. Start same-document transitions from the router navigation hook. For cross-document navigation, use the browser's native opt-in on both documents. Fall back to a direct update when unsupported. For other layout changes, use FLIP (First, Last, Invert, Play): measure before and after the change, apply the inverse transform, then animate it to identity. Reuse installed Motion `layout` and `layoutId`, Svelte `flip` and `crossfade`, or Vue `TransitionGroup` where appropriate. |
| iOS | Within a SwiftUI view hierarchy, use `matchedGeometryEffect`. For supported pushes and sheets on iOS 18 or later, pair `matchedTransitionSource` with `navigationTransition(.zoom(sourceID:in:))`. In UIKit on iOS 18 or later, use `preferredTransition = .zoom` with its source provider. For custom interruptible transitions, pair `UIViewControllerAnimatedTransitioning` with `UIViewPropertyAnimator`. |
| Android | In Compose, use `SharedTransitionLayout`, `Modifier.sharedElement` or `sharedBounds`, `AnimatedContent`, and list item `Modifier.animateItem` as appropriate. Connect back gestures to Predictive Back. In the View system, use `MaterialContainerTransform` and shared-element transitions. |
| Flutter | Use `Hero` across routes, `OpenContainer` for cards when the `animations` package is available, and `AnimatedList` or implicit animations for rearrangement. |
| Desktop | For Electron and Tauri, use the web approach. Test support in Tauri's actual system WebView and retain the fallback. For native apps, measure both bounds in a common coordinate space and interpolate with native animation interfaces. |

## Acceptance after each item

List the changed files. Report each applicable check as passed, failed, or unverified, with evidence. Mark inapplicable checks and give the reason. Keep untested device or assistive technology behavior explicit.

| Check | What to verify |
| --- | --- |
| Geometry and identity | Compare first and last frames against the original resting states. Check the handoff for a one-pixel jump, a duplicate title, or an element disappearing and reappearing. Check the return path after scrolling. |
| Content boundaries | Cover long and short text, missing images, first and last items, empty lists, and scrolled lists. |
| Interruption | Test rapid repeated activation, reverse navigation during motion, and cancellation halfway through a drag. |
| Platforms and input | Check supported phone and desktop layouts, light and dark appearance, reduced motion, keyboard operation, and screen reader focus and announcements. |
| Regression | Compare stationary screens before and after. Exercise the original action through its normal entry points. Run the existing test suite and report its result. |
