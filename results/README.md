# Results

eSpeak NG `master` at ee9fa7cc (1.53.0), before and after 5 Kannada changes: long stops, a tapped ರ, ೞ and decomposed vowel signs, number words, and a zero-width joiner after the virama. "Correct" means every phoneme matches; PER is the phoneme error rate. Run on 22 November 2026.

Each change is 1 commit on ee9fa7cc, in a branch of a fork of eSpeak NG: [kn-long-stops](https://github.com/prasadus92/espeak-ng/tree/kn-long-stops), [kn-tap-r](https://github.com/prasadus92/espeak-ng/tree/kn-tap-r), [kn-zha-and-vowel-signs](https://github.com/prasadus92/espeak-ng/tree/kn-zha-and-vowel-signs), [kn-number-words](https://github.com/prasadus92/espeak-ng/tree/kn-number-words) and [kn-zwj-after-virama](https://github.com/prasadus92/espeak-ng/tree/kn-zwj-after-virama). Each `only-*.json` is 1 branch built on its own, and `after.json` is all 5 merged.

The rules in `rules/` and the 5 changes were written while looking at these 683 items, so these are in-sample scores. WikiPron, below, is the check on words neither was written from.

| Set | Items | Before: correct | After: correct | Before: PER | After: PER |
|---|---|---|---|---|---|
| All | 683 | 44.2% | 99.7% | 11.17% | 0.09% |
| words | 568 | 50.5% | 100.0% | 9.49% | 0.0% |
| sentences | 50 | 12.0% | 96.0% | 14.1% | 0.43% |
| numbers | 65 | 13.8% | 100.0% | 16.83% | 0.0% |

| Word feature | Words | Before | After |
|---|---|---|---|
| anusvara_dental | 47 | 48.9% | 100.0% |
| anusvara_final | 12 | 50.0% | 100.0% |
| anusvara_labial | 20 | 65.0% | 100.0% |
| anusvara_other | 17 | 82.4% | 100.0% |
| anusvara_palatal | 15 | 53.3% | 100.0% |
| anusvara_retroflex | 28 | 71.4% | 100.0% |
| anusvara_velar | 26 | 53.8% | 100.0% |
| arkavattu | 69 | 69.6% | 100.0% |
| aspirate | 109 | 45.0% | 100.0% |
| cluster | 340 | 41.2% | 100.0% |
| decomposed | 10 | 20.0% | 100.0% |
| diphthong | 40 | 60.0% | 100.0% |
| final_consonant | 114 | 77.2% | 100.0% |
| final_inherent_a | 160 | 41.2% | 100.0% |
| final_long_vowel | 43 | 60.5% | 100.0% |
| final_short_vowel | 221 | 39.8% | 100.0% |
| geminate | 137 | 35.0% | 100.0% |
| geminate_aspirate | 25 | 0.0% | 100.0% |
| initial_vowel | 107 | 60.7% | 100.0% |
| nukta | 5 | 60.0% | 100.0% |
| old_letters | 10 | 0.0% | 100.0% |
| ra_ottu | 77 | 1.3% | 100.0% |
| retroflex | 187 | 52.9% | 100.0% |
| sibilant | 177 | 49.2% | 100.0% |
| visarga | 16 | 87.5% | 100.0% |
| vocalic_r | 35 | 0.0% | 100.0% |
| ya_ottu | 58 | 51.7% | 100.0% |
| ZWJ after virama | 8 | 0.0% | 100.0% |
| zwnj | 6 | 83.3% | 100.0% |

## Each change on its own

| Change | Items correct, of 683 | PER |
|---|---|---|
| upstream | 302 (44.2%) | 11.17% |
| long stops | 362 (53.0%) | 6.9% |
| tapped ರ | 499 (73.1%) | 5.72% |
| ೞ and vowel signs | 313 (45.8%) | 10.9% |
| number words | 326 (47.7%) | 10.11% |
| ZWJ after virama | 309 (45.2%) | 11.17% |
| all 5 changes | 681 (99.7%) | 0.09% |

## WikiPron

`tools/wikipron_check.py` on WikiPron's 1,713 Kannada words from Wiktionary: `data/scrape/tsv/kan_knda_broad.tsv` as of WikiPron commit [1b6fce9](https://github.com/CUNY-CL/wikipron/blob/1b6fce9d894e38eb65431676e4b2fcfc3db19db8/data/scrape/tsv/kan_knda_broad.tsv), SHA-256 `e6ab7c777166e9bc55b48f27fd525981f526205d9f268257baf09d77b656a486`, not copied here:

| Engine | Exact match |
|---|---|
| upstream | 1,043 (60.9%) |
| long stops only | 1,210 (70.6%) |
| tapped ರ only | 1,435 (83.8%) |
| all 5 changes | 1,624 (94.8%) |

The rules in `rules/orthography.toml` agree with 1,624 of the 1,713 WikiPron entries (94.8%). The rest use narrower vowel symbols (ɑ, ə, ŭ) or have entry slips, so 94.8% is the most an engine that follows these rules can score on that list.

## Still failing

2 sentences put a case ending on a number: `1956ರಂದು` and `10:30ಕ್ಕೆ`. eSpeak reads the number and then the ending as a separate word.
