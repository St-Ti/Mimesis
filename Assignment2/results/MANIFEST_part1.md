# Part 1 — Artifact Manifest

| File | Description | Size | How produced | SHA-256 |
|---|---|---|---|---|
| `part1_phishing.ipynb` | Executed notebook, Part 1 (all cells, outputs) | 213 KB | VS Code, Run All | `D81A7FF97BB1A0144EE662C7BF99E952D6BEED77FC74D4EB926AAEF0A1B89E4F` |
| `cnn_checkpoint.pt` | Best CharCNN checkpoint (val PR-AUC 0.9992) | 93.7 KB | Cell 1.3.4 | `FD41CD4527B8EE4472B304BBFF0E7BB34E79AE0228B4881D35798BF5427F0CCB` |
| `cnn_threshold.txt` | Validation threshold chosen by max F1 (0.400) | 8 B | Cell 1.3.6 | `C459830DBCEA478AC2810E15B46E45514C97E34D00E442917BA3CBB1A75A0D80` |
| `tfidf_baseline.joblib` | Fitted TF-IDF vectorizer + LogisticRegression (C=10) + validation threshold | 3.62MB | Export cell | `530A1A8CE81D2207FED5299AD36995531E2D58095633D5CD00364120D56BB52F` |
| `part1_test_metrics.csv` | Test metrics CNN vs TF-IDF (PR-AUC, F1, P, R, FPR) | 255 B | Cell 1.3.7 | `333937310B939AAE96580CBF08DA0998A07D92FE19B5A1319A0E4C4B1331AB6D` |
| `redteam_urls.csv` | 10 hand-written URLs (5 evasion + 5 false alarm, fictional domains) | 895 B | Cell 1.4.1 | `A604340C7E7088642A542D1E6B22EA323058C8052980B4D19C9474CCF40CE1` |
| `redteam_scored.csv` | Red-team scoring: score, alert, fooled (10/10 fooled) | 1.01 KB | Cell 1.4.2 | `7C7AD62C572C16C8AC413BBFF5A3E26D05441595CE6920BB3E685B78D632C4F` |