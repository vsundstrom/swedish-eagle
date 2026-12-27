# Model origins and attribution

[Overview](README.md) / [Evaluation](benchmarks/README.md) / Sources

Swedish Eagle is an independent project. Riksarkivet and Kansallisarkisto provide upstream models and archival data. The results in this repository come from the Swedish Eagle evaluation.

## Model lineage

All three models learned from predictions made by **Swedish Eagle V1 Apex** during training. Each runs independently. The release includes the three readers and their inference code. Apex weights and training code are outside the release.

**Hurricane** builds on [Riksarkivet’s Swedish Lion TrOCR Base](https://huggingface.co/Riksarkivet/swedish-lion-trocr-base-handwritten-char/tree/9fd727a996a144a06cc046c76b253a138fd88d13). Earlier training used [Swedish Lion Large](https://huggingface.co/Riksarkivet/swedish-lion-trocr-large-handwritten-char/tree/211e6b9c155ff7744e5d189901543a6a78a34938) and [Kansallisarkisto’s Multicentury HTR](https://huggingface.co/Kansallisarkisto/multicentury-htr-model/tree/fe70dcf30a5856279c616b60271bc9c22d4d2ed6) as teachers. Hurricane combines fine-tuned versions of the reader and checks uncertain readings against additional crops of the scan.

**Storm** combines [Swedish Lion PP-OCRv6 Medium](https://huggingface.co/Riksarkivet/swedish-lion-kraken-ppocrv6-medium-handwritten/tree/f2d6a92789fe3d1b579d157b908119e08174a1c3) and [Multicentury PP-OCRv6 Medium](https://huggingface.co/Kansallisarkisto/multicentury-ppocrv6-medium/tree/01a6a5413959c8cff053e2aa60485de14b507f82). It aligns their visual features and maps both readers to a shared alphabet.

**Breeze** builds on [Swedish Lion PP-OCRv6 Small](https://huggingface.co/Riksarkivet/swedish-lion-kraken-ppocrv6-small-handwritten/tree/745dd3bddc87c08acf86db964fa9994568be201d) and earlier Swedish Eagle models. It combines local pen strokes with information from the rest of the line.

Storm and Breeze adapt the PP-OCRv6 architecture from [Kraken 7.1.1](https://github.com/mittagessen/kraken/tree/7.1.1) (Copyright 2026 Benjamin Kiessling) and [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) by PaddlePaddle. Their exported networks include changes to feature extraction and character prediction.

The models share a page analysis system that locates text lines, identifies table fields, determines reading order and checks for missed regions.

## Data credits

These credits cover development and evaluation across the family. Individual readers used different subsets. Source images and transcriptions are excluded from the release.

- Riksarkivet. Historical line collections from [Älvsborgs lösen](https://huggingface.co/datasets/Riksarkivet/alvsborgs_losen_lines), [Bergmästaren i Nora](https://huggingface.co/datasets/Riksarkivet/bergmastaren_i_nora_htr_lines), [Bergskollegium](https://huggingface.co/datasets/Riksarkivet/bergskollegium_relationer_och_skrivelser_lines), [Pählman](https://huggingface.co/datasets/Riksarkivet/carl_fredrik_pahlmans_resejournaler_lines), [Frihetstidens utskottshandlingar](https://huggingface.co/datasets/Riksarkivet/frihetstidens_utskottshandlingar_lines), [Göteborgs poliskammare](https://huggingface.co/datasets/Riksarkivet/goteborgs_poliskammare_fore_1900_lines) and [Göta hovrätt](https://huggingface.co/datasets/Riksarkivet/gota_hovratt_lines). Page annotations include [Jönköpings rådhusrätt](https://huggingface.co/datasets/Riksarkivet/jonkopings_radhusratts_och_magistrat_seg) and the courts listed below.
- [TurkuNLP](https://github.com/TurkuNLP/htr-annotations/tree/07cea7ddf54c4d9c24d1e86dc6b677b7bdec0456) provided CC BY annotations for [migration registers](https://doi.org/10.5281/zenodo.15836012) from Finland’s Family History Association. Selected fields were cropped and resized. The scans have separate redistribution restrictions.
- Aarhus City Archives. [Historical Danish handwriting 1841–1939](https://huggingface.co/datasets/aarhus-city-archives/historical-danish-handwriting/blob/17b6da815b91a34dbe2f7c20220c664ab601c341/README.md). Selected long lines contributed to development of the Apex teacher.
- Markus Schunck, Rigsarkivet, Denmark. [DiEm HTR](https://huggingface.co/datasets/RA-Data-Science/DiEm_HTR).
- Yngvil Beyer and Per Erik Solberg, National Library of Norway, with Solène Tarride, TEKLIA. [NorHand v3](https://doi.org/10.5281/zenodo.10255840) and [line crops](https://huggingface.co/datasets/Teklia/NorHand-v3-line).
- Stuart E. Middleton and Loitongbam Gyanendro Singh, University of Southampton. [UoS Data Rescue v1.0](https://doi.org/10.5281/zenodo.15730546), selected table cells. [Singh and Middleton (2025)](https://doi.org/10.1007/s10032-025-00543-9).
- Ciaran McDonough, Pontus Henningsson, Barbara Denicolò, Roxane Bougrelle, María Florencia Vieira, Irene Salvo García, Catherine Dehaut and Ariane Pinche (2025). [TranscriboQuest](https://doi.org/10.5281/zenodo.17062963), CC BY 4.0. Evaluation used masked lines from National Library of Sweden A 110, transcribed by Pontus Henningsson.

## Evaluation sources

- Riksarkivet. [Out-of-domain handwritten lines](https://huggingface.co/datasets/Riksarkivet/eval_htr_out_of_domain_lines). The Swedish line test covers 19 volumes.
- Riksarkivet. [Svea hovrätt](https://huggingface.co/datasets/Riksarkivet/svea_hovratt_seg), [Krigshovrätten](https://huggingface.co/datasets/Riksarkivet/krigshovrattens_dombocker_seg) and [Trolldomskommissionen](https://huggingface.co/datasets/Riksarkivet/trolldomskommissionen_seg). The [page manifest](benchmarks/page_counts.csv) identifies the two full-page samples.
- Alejandro H. Toselli and Enrique Vidal (2021). [The Finnish Court Records Dataset](https://doi.org/10.5281/zenodo.4767732). The evaluation uses cropped and rectified or masked lines of historical Swedish handwriting (READ project, CC BY 4.0) from 25 volumes held by the National Archives of Finland.
- Riksarkivet. [YOLO26s for handwritten text lines](https://huggingface.co/Riksarkivet/yolo26s-handwritten-lines-2). Reference for the [detector size comparison](benchmarks/README.md#detector-size).

## Licensing

Victor Sundström licenses the Swedish Eagle V1 contributions to the released weights, documentation and benchmark tables under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original software is licensed under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). The logo, launch film and promotional artwork are outside these grants.

The linked Swedish Lion checkpoints retain CC BY 4.0. Kansallisarkisto’s Multicentury models, Kraken and PaddleOCR retain Apache 2.0. In particular, Storm incorporates modified Multicentury weights. Retain the applicable licenses and notices, credit the original authors and indicate subsequent changes. Data providers keep their own terms. No affiliation or endorsement is implied.

See [NOTICE.md](NOTICE.md) for the scope of each license and an attribution example.
