# Mock

A clickable page with invented data that the owner uses as if it were the app. It settles the flow, the layout and the wording while changing them is still cheap. Its code is thrown away.

## Start

Settle the flow first: the steps a user takes, from the first screen to the result. When the owner has no picture of the layout yet, begin with two or three rough variants that differ in structure; `mattpocock-skills:prototype` describes how. Once a direction is chosen, continue with one mock and refine that.

## Build

- **One self-contained HTML file**, which opens on the owner's phone and computer without installing anything. Publish it as a private page when the session can, at one address that stays the same across versions.
- **The app's own look**: its colors, components, icons and words, taken from the UI standards and the existing screens. For a new app, take them from the framework it will use.
- **The whole flow**, with every control either working or visibly marked as not available yet.
- **Invented data, marked as such**, in the amounts and with the faults of real use: nothing yet, one item, a thousand items, a wrong file, a long wait, a failure, a limit reached. Say in the message how to reach each one.
- **Room for later**: where the first version leaves room for more, show once how the screen would grow.

Click through every path yourself, at desktop and phone size, in dark and light when the app has both, before the owner sees it.

## Refine

Send the link with what to try, where the mock differs from what was agreed, what it does not show, and one question. Then, for each reaction:

1. Look for the reason behind it. "This feels off" about one field can mean that the choice sits in the wrong step.
2. Change the mock, and check the path you changed again.
3. Say what changed, and name each earlier decision that the change overturns, so the owner can confirm it.
4. Note the decision for the plan.

When something you added on your own makes the work larger, name its cost and ask whether it belongs in the first version.

Repeat until the owner approves. "Looks good" about one part approves that part.

## Keep

Keep the approved version where the issues can link to it. If it is not published at a lasting address, commit it to a branch that is not merged.
