# The nineteen names

**Zeel Patel · Independent research note · 21 December 2026**

[Trace the 14 tablet faces](https://kapersky1337.github.io/nineteen-names/) · [Read the analysis](study/README.md) · [Download the evidence](study.zip)

In 2020 Brent Davis and Miguel Valério proposed that 19 recurring labels in Linear A might follow a circuit around Haghia Triada. Their edited lists admit many circular arrangements. Do they single out one if we prefer a route with fewer gaps?

With their displayed directions, exactly one of 2,317,926 compatible circles minimizes skipped labels. It is the proposed circle. With the two sides of HT 85 kept in sequence and directions elsewhere inferred, the result comes down to a swap of 18 and 19. Both score 41. [See the swap by hand](study/replication/README.md).

This study tests an ordering hypothesis. What the labels mean and whether they describe an actual journey remain open. It uses the selections in [Davis and Valério (2020), pp. 27–30](https://doi.org/10.2307/j.ctv1q26kwq.9). It has not been peer reviewed.

## Rebuild the page

Open index.html locally for the interactive figure. The release embeds the data and fonts. To rebuild with Node.js 24, run the commands below from the project root. The automated interface checks use an installed Google Chrome. The [calculations](study/README.md) use only Python and C++.

```sh
cd source
npm ci
npm run build
npm test
```

Original analysis, software and figure by Zeel Patel. The data are numerical projections of published inscriptions. Transcription choices and prior work are credited in the study. The site includes no photographs or scanned editions. Font copyright and license notices for DM Sans, Instrument Serif and IBM Plex Mono are embedded in index.html.

## A separate test with all 58 entries

[Change the weight of HT 85](https://kapersky1337.github.io/nineteen-names/#revisits) or [reproduce both exact searches](study/revisits/README.md). If repeat visits are allowed, the published circle wins by a single skip. The same runner-up comes second under three different readings. Counting one repeated sequence on HT 9 only once overturns the result with all 58 entries.
