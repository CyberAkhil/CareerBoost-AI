"""
In-Memory Vector Store — A lightweight RAG retrieval system using TF-IDF + cosine similarity.
Replaces ChromaDB to avoid C++ build tool dependency on Windows.
Seeded from company_seed.json on startup.
"""
import json
import math
import re
from pathlib import Path
from collections import defaultdict

# Module-level state
_documents: list[str] = []
_metadatas: list[dict] = []
_tfidf_matrix: list[list[float]] = []
_vocab: dict[str, int] = {}
_idf: list[float] = []
_initialized = False


# ── TF-IDF Utilities ────────────────────────────────────────────────────────

def _tokenize(text: str) -> list[str]:
    """Simple word tokenizer — lowercase, alphanumeric only."""
    return re.findall(r'[a-z0-9]+', text.lower())


def _build_vocab(documents: list[str]) -> dict[str, int]:
    vocab = {}
    idx = 0
    for doc in documents:
        for token in _tokenize(doc):
            if token not in vocab:
                vocab[token] = idx
                idx += 1
    return vocab


def _tf(tokens: list[str], vocab: dict[str, int]) -> list[float]:
    counts = defaultdict(int)
    for t in tokens:
        if t in vocab:
            counts[vocab[t]] += 1
    vec = [0.0] * len(vocab)
    total = len(tokens) or 1
    for idx, cnt in counts.items():
        vec[idx] = cnt / total
    return vec


def _compute_idf(documents: list[str], vocab: dict[str, int]) -> list[float]:
    N = len(documents)
    df = [0] * len(vocab)
    for doc in documents:
        tokens_set = set(_tokenize(doc))
        for t in tokens_set:
            if t in vocab:
                df[vocab[t]] += 1
    idf = [math.log((N + 1) / (d + 1)) + 1 for d in df]
    return idf


def _tfidf_vec(text: str) -> list[float]:
    tokens = _tokenize(text)
    tf = _tf(tokens, _vocab)
    vec = [tf[i] * _idf[i] for i in range(len(_vocab))]
    # L2 normalize
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _cosine_sim(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


# ── Public API ───────────────────────────────────────────────────────────────

async def init_vector_store():
    """Initialize the in-memory vector store and seed with company data."""
    global _documents, _metadatas, _tfidf_matrix, _vocab, _idf, _initialized

    if _initialized:
        print("[OK] Vector store already initialized.")
        return

    print("[*] Building in-memory vector store...")
    await _seed_company_data()

    # Build TF-IDF index
    _vocab.update(_build_vocab(_documents))
    _idf.extend(_compute_idf(_documents, _vocab))
    _tfidf_matrix.extend(_tfidf_vec(doc) for doc in _documents)

    _initialized = True
    print(f"[OK] Vector store ready: {len(_documents)} document chunks indexed.")


async def _seed_company_data():
    """Load company_seed.json and create text chunks for retrieval."""
    seed_path = Path(__file__).parent.parent / "data" / "company_seed.json"
    with open(seed_path, "r", encoding="utf-8") as f:
        companies = json.load(f)

    for company in companies:
        cname = company["name"]

        # Chunk 1: JD + skills
        jd_text = (
            f"Company {cname} roles {' '.join(company['roles'])} "
            f"required skills {' '.join(company['required_skills'])} "
            f"job description {company['jd']} "
            f"difficulty {company['difficulty']} package {company['avg_package_lpa']}"
        )
        _documents.append(jd_text)
        _metadatas.append({"company_name": cname, "type": "jd"})

        # Chunk 2: Interview Q&A
        iq_parts = [
            f"question {iq['question']} answer {iq['answer']} type {iq['type']}"
            for iq in company["interview_questions"]
        ]
        iq_text = f"Company {cname} interview questions " + " | ".join(iq_parts)
        _documents.append(iq_text)
        _metadatas.append({"company_name": cname, "type": "interview_questions"})

        # Chunk 3: Reviews
        rev = company["reviews"]
        rev_text = (
            f"Company {cname} reviews difficulty {rev['difficulty']} "
            f"rounds {rev['rounds']} summary {rev['summary']} "
            f"key topics {' '.join(rev['key_topics'])} tips {' '.join(rev['tips'])}"
        )
        _documents.append(rev_text)
        _metadatas.append({"company_name": cname, "type": "reviews"})


def retrieve_company_context(company_name: str, query: str = "", n_results: int = 4) -> str:
    """
    Retrieve most relevant document chunks using TF-IDF cosine similarity.
    Filters by company_name where possible.
    """
    if not _initialized or not _documents:
        return f"No data available for {company_name}."

    # Build query vector
    full_query = f"{company_name} {query}"
    q_vec = _tfidf_vec(full_query)

    # Score all documents
    scored = [
        (i, _cosine_sim(q_vec, _tfidf_matrix[i]))
        for i in range(len(_documents))
    ]

    # Prefer company-specific chunks
    company_scores = [
        (i, score) for i, score in scored
        if _metadatas[i].get("company_name", "").lower() == company_name.lower()
    ]

    if company_scores:
        company_scores.sort(key=lambda x: x[1], reverse=True)
        top_indices = [i for i, _ in company_scores[:n_results]]
    else:
        # Fall back to global search
        scored.sort(key=lambda x: x[1], reverse=True)
        top_indices = [i for i, _ in scored[:n_results]]

    if not top_indices:
        return f"No specific data found for {company_name}."

    chunks = [_documents[i] for i in top_indices]
    return "\n\n---\n\n".join(chunks)
