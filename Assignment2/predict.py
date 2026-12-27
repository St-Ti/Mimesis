"""Offline inference for the two Assignment 2 neural detectors.

Usage:
    python predict.py input.csv output.csv
    python predict.py input.csv output.csv --models models

Inputs are strings only: no fetching, resolving or visiting URLs.
"""
from pathlib import Path
import argparse
import ast
import json
import re

import pandas as pd
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence


class CharCNN(nn.Module):
    """Exact architecture and parameter names from part1_phishing.ipynb."""
    def __init__(self, V, emb_dim=32, n_filters=128, kernel=5, drop=0.3):
        super().__init__()
        self.emb = nn.Embedding(V, emb_dim, padding_idx=0)
        self.conv = nn.Conv1d(emb_dim, n_filters, kernel_size=kernel)
        self.relu = nn.ReLU()
        self.drop = nn.Dropout(drop)
        self.fc = nn.Linear(n_filters, 1)

    def forward(self, x):
        x = self.emb(x).permute(0, 2, 1)
        x = self.relu(self.conv(x))
        x = x.max(dim=2).values
        x = self.drop(x)
        return self.fc(x).squeeze(1)


class LogGRU(nn.Module):
    """Exact packed GRU architecture from part2_logs.ipynb."""
    def __init__(self, vocab_size, embedding_dim=16, hidden_dim=64):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.gru = nn.GRU(embedding_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, 1)

    def forward(self, ids, lengths):
        embedded = self.embedding(ids)
        packed = pack_padded_sequence(
            embedded, lengths.cpu(), batch_first=True, enforce_sorted=False
        )
        _, hidden = self.gru(packed)
        return self.fc(hidden[-1]).squeeze(-1)


def encode_url(url, vocab, L):
    # Raw, case-sensitive characters exactly as during CNN training.
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL cannot be empty.")
    ids = [vocab.get(ch, 1) for ch in url[:L]]
    return ids + [0] * (L - len(ids))


def parse_events(value):
    # Same supported string formats as Part 2.
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Event list cannot be empty.")
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        parsed = None
    if isinstance(parsed, (list, tuple)):
        seq = tuple(str(e).strip() for e in parsed)
    else:
        seq = tuple(re.findall(r"[^\s,\[\]()'\"]+", value))
    if not seq or not all(re.fullmatch(r"E\d+", e) for e in seq):
        raise ValueError(f"Expected event IDs such as E5 E22, got {value!r}")
    return seq


def encode_events(value, vocab, L, pad, unk):
    retained = parse_events(value)[:L]
    ids = [vocab.get(event, unk) for event in retained]
    length = len(ids)
    return ids + [pad] * (L - length), length


def check_threshold(value):
    threshold = float(value)
    if not 0.0 <= threshold <= 1.0:
        raise ValueError(f"Invalid saved threshold: {threshold}")
    return threshold


def score_urls(values, models_dir, batch_size=256):
    checkpoint = torch.load(
        models_dir / "cnn_checkpoint.pt", map_location="cpu", weights_only=True
    )
    vocab, V, L = checkpoint["vocab"], int(checkpoint["V"]), int(checkpoint["L"])
    if L < 5 or V != len(vocab) + 2:
        raise ValueError("CNN checkpoint vocabulary or sequence length is invalid.")
    threshold = check_threshold((models_dir / "cnn_threshold.txt").read_text().strip())
    model = CharCNN(V)
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    scores = []
    with torch.inference_mode():
        for start in range(0, len(values), batch_size):
            encoded = [encode_url(u, vocab, L) for u in values[start:start + batch_size]]
            X = torch.tensor(encoded, dtype=torch.long)
            scores.extend(torch.sigmoid(model(X)).tolist())
    return scores, threshold, "CharCNN"


def score_logs(values, models_dir, batch_size=256):
    config = json.loads((models_dir / "log_config.json").read_text(encoding="utf-8"))
    if config["model_type"] != "GRU" or config["truncation"] != "first_L":
        raise ValueError("Unsupported saved sequence model or truncation method.")
    vocab = config["vocab"]
    L, pad, unk = int(config["max_length"]), int(config["pad_index"]), int(config["unk_index"])
    if L < 1 or pad != 0 or unk != 1 or int(config["vocab_size"]) != len(vocab) + 2:
        raise ValueError("Invalid GRU vocabulary, padding or sequence length.")
    threshold = check_threshold(config["threshold"])
    model = LogGRU(
        int(config["vocab_size"]), int(config["embedding_dim"]), int(config["hidden_dim"])
    )
    model.load_state_dict(torch.load(
        models_dir / "log_gru.pt", map_location="cpu", weights_only=True
    ))
    model.eval()
    scores = []
    with torch.inference_mode():
        for start in range(0, len(values), batch_size):
            encoded = [
                encode_events(v, vocab, L, pad, unk)
                for v in values[start:start + batch_size]
            ]
            X = torch.tensor([ids for ids, _ in encoded], dtype=torch.long)
            lengths = torch.tensor([length for _, length in encoded], dtype=torch.long)
            scores.extend(torch.sigmoid(model(X, lengths)).tolist())
    return scores, threshold, "LogGRU"


def predict_csv(input_path, output_path, models_dir):
    input_path, output_path, models_dir = map(Path, (input_path, output_path, models_dir))
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output must have different filenames.")
    # All source fields are preserved as CSV text, including empty fields.
    frame = pd.read_csv(input_path, dtype=str, keep_default_na=False)
    candidate_columns = [c for c in ("url", "events") if c in frame.columns]
    if len(candidate_columns) != 1:
        raise ValueError("Input must have exactly one of the columns: url or events.")
    if frame.empty:
        raise ValueError("Input CSV contains no rows.")
    if "score" in frame.columns or "alert" in frame.columns:
        raise ValueError("Use the original input CSV, not an already scored output.")
    column = candidate_columns[0]
    scorer = score_urls if column == "url" else score_logs
    scores, threshold, detector = scorer(frame[column].tolist(), models_dir)
    if len(scores) != len(frame) or not all(0 <= s <= 1 for s in scores):
        raise RuntimeError("Model returned invalid scores.")
    frame["score"] = scores
    # Compare the unrounded model score to the saved validation threshold.
    frame["alert"] = (frame["score"] >= threshold).astype(int)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, index=False)
    print(f"Model: {detector} | validation threshold: {threshold:.8f}")
    print(f"Rows: {len(frame)} | Alerts: {int(frame['alert'].sum())}")
    print(f"Saved: {output_path}")
    return frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with url or events column")
    parser.add_argument("output", type=Path, help="Output CSV with score and alert")
    parser.add_argument(
        "--models", type=Path, default=Path(__file__).resolve().parent / "models",
        help="Folder holding the saved CNN and GRU artifacts"
    )
    args = parser.parse_args()
    predict_csv(args.input, args.output, args.models)


if __name__ == "__main__":
    main()
