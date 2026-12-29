"""Turn text into vectors, so that similar meanings can be found without shared words."""

import hashlib
import os
from pathlib import Path

import numpy as np

INDEX = Path(__file__).resolve().parent.parent / "index"


class Embedder:
    def __init__(self, model_name: str):
        # Imported here because it is slow and not needed for keyword-only search.
        from sentence_transformers import SentenceTransformer

        self.name = model_name
        self.model = SentenceTransformer(model_name, device="cpu")
        # E5 models are trained with these labels in front of the text.
        self.prefixes = ("query: ", "passage: ") if "e5" in model_name.lower() else ("", "")

    def query(self, text: str) -> np.ndarray:
        return self._encode([self.prefixes[0] + text])[0]

    def documents(self, texts: list[str]) -> np.ndarray:
        """Vectors are saved on disk, so only new or changed text is computed again."""
        path = INDEX / f"{self.name.replace('/', '--')}.npz"
        saved = {}
        if path.exists():
            with np.load(path) as data:
                saved = dict(data.items())
        keys = [hashlib.sha256(text.encode()).hexdigest() for text in texts]
        new = {key: text for key, text in zip(keys, texts) if key not in saved}
        if new:
            vectors = self._encode([self.prefixes[1] + text for text in new.values()])
            saved.update(zip(new, vectors))
            INDEX.mkdir(exist_ok=True)
            # Write to another name first, so a crash cannot leave half a file.
            partial = path.with_suffix(".partial.npz")
            np.savez(partial, **{key: saved[key] for key in dict.fromkeys(keys)})
            os.replace(partial, path)
        return np.stack([saved[key] for key in keys])

    def _encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False, batch_size=8)
