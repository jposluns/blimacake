# Import log

Per-recipe record of how each recipe entered the archive. One section per
import batch. Complements the machine-readable `_meta/source-map.csv`.

Template per recipe:

```text
### <recipe slug>
- Source: <source_url> (wp_guid: <guid>)
- WP categories: [...]  -> archive categories: [...]
- Images imported: N (list filenames)
- Quantities verified against source: yes/no, by whom, date
- Discrepancies / decisions: <none | describe + how flagged>
```

---

_No imports yet (Phase 0)._
