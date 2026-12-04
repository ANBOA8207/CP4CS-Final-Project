# Data Sources

## Training Corpus (Features 2 & 4)
- **Title:** Alice's Adventures in Wonderland
- **Author:** Lewis Carroll
- **Year:** 1865 (Public Domain)
- **Source:** Project Gutenberg, eBook #11
- **Book Page URL:** https://www.gutenberg.org/ebooks/11
- **Plain Text URL:** https://www.gutenberg.org/files/11/11-0.txt
- **Local File:** `data/alice.txt`
- **Notes:** Plain-text UTF-8 edition (fetched from Project Gutenberg XMission mirror `https://mirrors.xmission.com/gutenberg/1/11/11-0.txt`) with the Project Gutenberg start/end markers removed so only the story text is used for training.

## English Word List (Feature 5)
- **Title:** English Words (`words_alpha.txt`)
- **Maintainer / Repository:** dwyl/english-words (derived from public word datasets)
- **License:** The Unlicense (Public Domain Dedication)
- **Repository URL:** https://github.com/dwyl/english-words
- **Raw Text URL:** https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt
- **Local File:** `data/words.txt`
- **Notes:** Lowercase alphabetic English word list, one word per line, used for set-based spell checking.

## English Stopwords List (Feature 7)
- **Title:** Stopwords ISO — English (`stopwords-en.txt`)
- **Author / Maintainer:** stopwords-iso contributors
- **License:** MIT License (confirmed from repository `LICENSE`)
- **Repository URL:** https://github.com/stopwords-iso/stopwords-en
- **Raw Text URL:** https://raw.githubusercontent.com/stopwords-iso/stopwords-en/master/stopwords-en.txt
- **Local File:** `data/stopwords.txt`
- **Notes:** Lowercase English stopwords list (1,298 entries), one word per line, optionally ignored when analysing user transcripts.
