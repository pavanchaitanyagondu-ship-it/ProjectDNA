"""Vector store: FAISS CPU IndexFlatIP on normalized vectors (= cosine).
If faiss-cpu cannot be imported (some Windows setups), an interchangeable
NumPy cosine backend is used and reported honestly via backend_name().
Index + metadata persist under data/faiss/ with the embedding model name
AND vector dimension recorded (the dimension now depends on the local
Ollama embedding model). A model or dimension change invalidates the
stored index: the stale files are deleted so incompatible vectors are
never mixed, and the index is rebuilt on the next analysis."""
import json
import numpy as np
from app import config

try:
    import faiss  # type: ignore
    _FAISS = True
except Exception:  # noqa: BLE001
    faiss = None
    _FAISS = False

INDEX_DIR = config.DATA_DIR / "faiss"


def backend_name() -> str:
    if config.VECTOR_BACKEND == "numpy":
        return "numpy-cosine"
    return "faiss-cpu" if _FAISS else "numpy-cosine (faiss unavailable)"


class VectorStore:
    def __init__(self, model: str):
        self.model = model
        self.vectors = None
        self.metadata = []
        self.index = None

    def build(self, vectors, metadata):
        arr = np.array(vectors, dtype="float32")
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.vectors = arr / norms
        self.metadata = metadata
        if _FAISS and config.VECTOR_BACKEND != "numpy":
            self.index = faiss.IndexFlatIP(self.vectors.shape[1])
            self.index.add(self.vectors)
        return self

    def search(self, query_vector, top_k=5):
        q = np.array([query_vector], dtype="float32")
        norm = np.linalg.norm(q) or 1.0
        q = q / norm
        k = min(top_k, len(self.metadata))
        if k == 0:
            return []
        if self.index is not None:
            scores, idxs = self.index.search(q, k)
            pairs = list(zip(idxs[0].tolist(), scores[0].tolist()))
        else:  # NumPy cosine: dot of normalized vectors
            sims = (self.vectors @ q[0]).tolist()
            pairs = sorted(enumerate(sims), key=lambda p: -p[1])[:k]
        return [{"metadata": self.metadata[i], "score": float(s)}
                for i, s in pairs if i >= 0]

    @property
    def dimension(self):
        if self.vectors is not None and len(self.vectors):
            return int(self.vectors.shape[1])
        if self.index is not None:
            return int(self.index.d)
        return 0

    def persist(self):
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        meta = {"model": self.model, "dimension": self.dimension,
                "backend": backend_name(),
                "count": len(self.metadata), "metadata": self.metadata}
        (INDEX_DIR / "index_metadata.json").write_text(json.dumps(meta), encoding="utf-8")
        if self.index is not None:
            faiss.write_index(self.index, str(INDEX_DIR / "index.faiss"))
        elif self.vectors is not None:
            np.save(INDEX_DIR / "vectors.npy", self.vectors)

    @classmethod
    def _delete_stale(cls):
        for name in ("index_metadata.json", "index.faiss", "vectors.npy"):
            try:
                (INDEX_DIR / name).unlink(missing_ok=True)
            except OSError:
                pass

    @classmethod
    def load(cls, model: str, dimension: int = None):
        """Load persisted index; return None if absent. If the stored
        model or dimension differs from the requested one, delete the
        stale index files and return None (rebuild required)."""
        meta_path = INDEX_DIR / "index_metadata.json"
        if not meta_path.exists():
            return None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            cls._delete_stale()
            return None
        if meta.get("model") != model or (
                dimension and meta.get("dimension") not in (None, dimension)):
            cls._delete_stale()  # incompatible vectors must not be mixed
            return None
        store = cls(model)
        store.metadata = meta["metadata"]
        faiss_path, npy_path = INDEX_DIR / "index.faiss", INDEX_DIR / "vectors.npy"
        if _FAISS and faiss_path.exists():
            store.index = faiss.read_index(str(faiss_path))
        elif npy_path.exists():
            store.vectors = np.load(npy_path)
        else:
            return None
        if dimension and store.dimension not in (0, dimension):
            cls._delete_stale()
            return None
        return store
