# Review desk acceptance

Before the first render, freeze four equally weighted criteria scored 1 to 5. Can a reviewer identify the question and proposed answer in five seconds? Can they see the exact text joining the sources? Can they compare alternatives and challenge a result? Can they read and operate the desk at 1440 and 390 pixels? Give two fresh readers the same screenshots without implementation notes. Keep a revision when the combined score rises without a drop greater than 0.25 from either reader. Fix functional and accessibility defects independently. Require search, method switching, inspection of a failure, source links, notes, export, benchmark and import to work. Preserve the original evidence and scoring regardless of UI changes.

| Round | Editor scores | Judge scores | Combined mean | Decision |
|---|---|---|---:|---|
| 1 | 5, 5, 3, 4 | 5, 5, 3, 4 | 4.25 | Both readers had to remember the other methods' answers and titles. |
| 2 | 5, 4, 4, 4 | 5, 5, 4, 4 | 4.375 | Keep the comparison rows. One reader wanted context for the mention. The other lost the selected answer while scrolling on mobile. |
| 3 | 5, 5, 4, 4 | 5, 5, 4, 4 | 4.50 | Keep literal phrase context and a pinned jump back to the mobile comparison. Long passages still separate the editor from the controls. |
| 4 | 5, 5, 4, 4 | 5, 5, 4, 4 | 4.50 | Reverted the collapsed mobile excerpt. It tied the previous result. |
| 5 | 5, 5, 3, 4 | 5, 5, 4, 4 | 4.375 | Reverted the additional mobile decision shortcut. The previous version still scored higher. |

We stopped after two changes failed to improve the score. The retained desk shows all four answers and titles. It displays one method's full evidence at a time. The pinned mobile bar returns to method selection. The reviewers were separate low-effort Astra sessions. These scores are design feedback, not a human usability study.
