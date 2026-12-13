# Guide navigation and language audit

On the baseline revision, the guide grid did not disclose destination
language. The site's language switch could label Russian guide text as
English for assistive technology, and a preference saved for a skill
could keep the guide index's bilingual labels on a different language
from the menu. The overview also advertised full text for every roadmap
and included a portfolio résumé among the learning cards.

The overview now describes the authored guides without claiming complete
coverage of every roadmap. Guide cards identify their destination language.
Article titles and bodies identify their authored language even when the
menu switches. Guide menus and localized labels follow the site language
without overwriting the separate skill preference. The résumé is absent
from the learning cards and adjacent-guide navigation; its direct page
and career link were not changed.

The browser regression checks a Russian guide from both EN and RU profiles,
at 1440 and 320 pixels, with a deliberately conflicting skill preference.
It enters from the overview with the keyboard, toggles the menu on the
article, verifies that the article remains marked Russian, and navigates
back. A separate script-disabled page checks the authored language marker
and ordinary fallback link. Baseline failed the missing destination language
assertion. These are markup, keyboard, and viewport checks, not a claim
of full WCAG conformance or a manual screen-reader evaluation.

References: [WCAG 2.2: Language of Page](https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html)
and [Language of Parts](https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html).
No unreviewed guide's content was marked reviewed because of this work.
