---
name: refresh-iso-standards
description: Check and update ko-iso's bundled country, region, and language definitions when refreshing dependencies or asked to review the standards. Preserve existing code lookups where compatible with current assignments.
---

# Refresh ko-iso standards data

Run this check on every dependency refresh, including tooling and GitHub Actions updates. Record the source dates and the outcome in the PR or task report, even when the data needs no changes.

## Check the sources

- Check the current [ISO 3166-1 edition](https://www.iso.org/standard/72482.html) and the [ISO country-code register](https://www.iso.org/obp/ui/#search/code/). Compare the embedded `country/all-countries.kt` JSON with [the project's upstream country list](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes/blob/master/all/all.json) and cross-check its code triples and region assignments against [UN M49](https://unstats.un.org/unsd/methodology/m49/overview/). Review ISO assignments before treating differences in display names, reservations, or UN coverage as changes. The country file contains subdivision references. It does not contain a subdivision catalog.
- Compare `language/iso-639-2.kt` with the Library of Congress [Sets 1 and 2 download](https://www.loc.gov/standards/iso639-2/ISO-639-2_utf-8.txt) and [change notices](https://loc.gov/standards/iso639-2/php/code_changes.php). The notices can be newer than the download. Apply relevant additions and name changes while retaining native names and existing bibliographic and terminology code lookups.
- Use the SIL [Set 3 code table](https://iso639-3.sil.org/code_tables/download_tables) to verify active assignments and names. Take distributable labels from the [IANA Language Subtag Registry](https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry), which is [available under CC0](https://www.iana.org/help/licensing-terms). IANA tracks ISO changes and can lag SIL. Use the SIL retirement table and IANA deprecation records to review retired or reassigned codes. BCP 47 itself is defined by [RFC 5646 and RFC 4647](https://www.rfc-editor.org/info/bcp47/).

## Apply and verify changes

From the repository root, download the source files to a temporary directory and preview the Set 3 changes.

```sh
standards_tmp=$(mktemp -d)
curl -fLsS 'https://iso639-3.sil.org/sites/iso639-3/files/downloads/iso-639-3.tab?download=1' -o "$standards_tmp/sil.tsv"
curl -fLsS 'https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry' -o "$standards_tmp/iana.txt"
python3 .agents/skills/refresh-iso-standards/scripts/refresh_set3.py "$standards_tmp/sil.tsv" "$standards_tmp/iana.txt"
```

Review the additions, changed labels and unmatched records. Rerun with `--write` to update the Kotlin literal. The script keeps previously published records, including retired codes and names that are still exposed through the public JSON string. The resolver uses the final row per code and gives Sets 1 and 2 precedence. Review shared identifiers across the language tables when an assignment changes. If a legacy assignment conflicts with a current one, keep the current meaning and document the compatibility impact. Leave non-conflicting country aliases in place.

Record the source version or date in the PR. Run `./gradlew jvmTest` locally and check the full `./gradlew check` in CI. Cover new lookups, current names, and representative legacy codes when the data changes. For an authorized release, use the repository's `publish.sh` workflow from green main and publish GitHub release notes that describe the data changes and any compatibility impact.
