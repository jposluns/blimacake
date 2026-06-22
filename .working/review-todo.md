# Review TODO — source-defect corrections deferred

Items here are genuine defects in the **source** (confirmed present on both the
WXR export and the public blimacake.com page), preserved verbatim per the
flag-don't-fix rule. They are queued for the owner to review and correct
deliberately (each as its own change with a CHANGELOG entry), rather than being
silently "fixed" during import.

| Opened | Recipe | Issue | Source-of-truth check | Status |
| --- | --- | --- | --- | --- |
| 2026-06-22 | `recipes/salads/hot-italian-giardiniera` | Olive ingredient lines are garbled: `1  jar pimento-stuffed` is incomplete and `green olives, chopped` is separated from it by the black-olive line. Most likely intended: `1 jar pimento-stuffed green olives, chopped`. | Confirmed garbled on the public page (<https://blimacake.com/hot-italian-giardiniera/>) as well as in the WXR. | Open — preserved verbatim; awaiting owner correction. |
| 2026-06-22 | `recipes/cakes/peach-blueberry-cake` | Peach filling line is garbled: `6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted` (incomplete/garbled phrasing). | Confirmed garbled on the public page (<https://blimacake.com/peach-blueberry-cake/>) as well as in the WXR. | Open — preserved verbatim; awaiting owner correction. |
| 2026-06-22 | `recipes/cakes/olive-oil-cake-2` | Several ingredient lines are missing their units: `1 1/2 kosher salt`, `1/2  baking soda`, `1/2 baking powder`, `1 1/3 extra-virgin olive oil`, `1 1/4 whole milk`, `1 1/2 grated orange zest`, `1/4 fresh orange juice`, `1/4 Grand Marnier`. | Missing units in the WXR source. | Open — preserved verbatim (NOT guessed); awaiting owner correction. |
| 2026-06-22 | `recipes/cakes/coffee-cake` | `1 1/2 baking soda` is missing its unit (teaspoons). | Missing unit in the WXR source. | Open — preserved verbatim (NOT guessed); awaiting owner correction. |
| 2026-06-22 | `recipes/cakes/pear-cranberry-crumble` | The filling step lists 'nutmeg' but no nutmeg appears in the ingredient list. | Mismatch present in the WXR source. | Open — preserved verbatim; awaiting owner decision. |
| 2026-06-22 | `recipes/cakes/mango-swirl-cheesecake` | The post is truncated mid-word in the final step (`5. To se`). | The WXR `content:encoded` itself ends there. | Open — preserved verbatim; the remainder of the serving step is missing upstream. |
| 2026-06-22 | `recipes/cakes/pecan-toffee-coffee-cake` | `1/2 tightly packed light brown sugar` is missing its unit (cup). | Missing unit in the WXR source. | Open — preserved verbatim (NOT guessed); awaiting owner correction. |
| 2026-06-22 | `recipes/cakes/perfect-cheesecake` | The post embeds a SECOND, self-contained recipe (a sour cherry pie filling) alongside the cheesecake. | Both recipes are in the one WXR post. | Open — kept in-file as a 'Cherry Pie Filling' section; owner to decide whether to split it into its own recipe (as was done for Julia's Cranberry Sauce). |
| 2026-06-22 | `recipes/desserts/vanilla-rice-pudding-with-dried-cranberries` | The WXR stored fraction characters as mojibake (`Â¾`, `Â½`, `Â¼`) from UTF-8 double-encoding. | Transport-encoding corruption in the WXR; the intended characters are ¾/½/¼. | Decoded to ¾/½/¼ on import (unambiguous corruption, not authored content) and noted in the recipe — listed here for visibility. |
