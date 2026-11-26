# kannada-speech-check

A test list and checker for how a speech engine pronounces Kannada. It runs [eSpeak NG](https://github.com/espeak-ng/espeak-ng), the open voice behind NVDA, Orca and several Android screen readers, on 683 Kannada items and compares its phonemes with the ones Kannada spelling calls for. eSpeak NG 1.53.0 says 44.2% of them right.

Kannada spelling is close to phonemic, so the expected phonemes come from rules instead of a hand-written transcription per word. The rules are data in [rules/orthography.toml](rules/orthography.toml): one phoneme per letter and vowel sign, the anusvara taking the nasal of the next consonant's place, doubled consonants as one long consonant, and the notation differences that do not count as errors.

## Test list

| File | Items | What it covers |
|---|---|---|
| [data/words.tsv](data/words.tsv) | 568 words | 465 picked from Kannada Wikipedia word counts by feature: doubled consonants, clusters, ra and ya subscripts, arkavattu, anusvara before each consonant class, visarga, ಋ and ೃ, word-final vowels and consonants. 58 English loanwords. 45 spelling cases: zero-width joiners and non-joiners, decomposed vowel signs, nukta, the old letters ೞ and ಱ |
| [data/sentences.tsv](data/sentences.tsv) | 50 sentences | Everyday sentences written for this list, 10 of them with numbers, dates or times |
| [data/numbers.tsv](data/numbers.tsv) | 65 items | Cardinals, years, Kannada digits, a decimal, dates and a time, each with the readings accepted |

Each item is tagged with the features it has by the patterns in [rules/categories.toml](rules/categories.toml), so results break down by feature.

## Use

Python 3.11 or later, no dependencies.

```bash
python -m kannada_speech_check expect ಅಕ್ಕ ಸಂಸ್ಕೃತ
python -m kannada_speech_check run --out results/mine.json --failures
python -m kannada_speech_check run --espeak path/to/espeak-ng --data-path path/to/build --out results/mine.json
python -m kannada_speech_check compare results/before.json results/mine.json
```

`run` uses `espeak-ng` from `PATH` unless you pass `--espeak` or set `ESPEAK_NG`. A word counts as correct when every phoneme matches after both sides are mapped to the same broad IPA; a word that the engine splits in 2 counts as wrong. The phoneme error rate is the edit distance over the expected length.

Two notes on what counts as an error:

- eSpeak writes a long nasal, liquid or fricative as the phoneme twice. These have no release, so the doubled phoneme sounds like one long consonant and is accepted. A stop written twice is released and closed again, so it is counted as 2 stops.
- English [ɹ] for ರ, lax vowels such as [ɪ], and a missing or extra phoneme are errors. Dental marks, tie bars, stress marks, ɐ for a and ɕ for ʃ are not.

## Results

eSpeak NG 1.53.0 goes from 302 of 683 items right (44.2%) to 681 (99.7%) with 5 Kannada changes. The changes were written against this list, so on 1,713 held-out words from WikiPron the gain is from 60.9% to 94.8%. Details, the 5 changes and each one on its own are in [results/README.md](results/README.md).

## Tools

- `tools/select_words.py` picks the Wikipedia part of the word list from a word-count file.
- `tools/wikipron_check.py` scores an engine, and these rules, against WikiPron's Kannada transcriptions from Wiktionary.
- `tools/rescore.py` scores saved engine output again after a change to the rules or the list.

```bash
uv run --with pytest pytest
```

## Related

- [kannadi](https://github.com/openkannada/kannadi): Kannada text normalization and akshara segmentation.
- [kannada-readiness](https://github.com/openkannada/kannada-readiness): the scorecard, whose task 9 asks whether a screen reader can read Kannada.
- [kannada-test-corpus](https://github.com/openkannada/kannada-test-corpus): every Kannada test set across Open Kannada, with source and license.

## License

Code is MIT OR Apache-2.0. The test list, rules and results are CC BY 4.0. The Wikipedia words were chosen from word counts of Kannada Wikipedia by its contributors; only the words are included. See [REUSE.toml](REUSE.toml).

Part of [Open Kannada](https://github.com/openkannada), free and open-source tools that make Kannada work properly on computers.
