"""Back-of-envelope calculators for LLM system design. Standard library only.

Every number you pass in is *your* assumption (prices, throughput, model shape).
The formulas are the point; plug in current figures from your provider or benchmarks.
"""

import argparse
import math


def request_cost(in_tokens, out_tokens, price_in_per_m, price_out_per_m,
                 cached_fraction=0.0, cache_read_discount=0.9):
    """USD for one request. cached_fraction of input is read from a prompt cache at a discount."""
    cached = in_tokens * cached_fraction
    fresh = in_tokens - cached
    in_cost = (fresh + cached * (1 - cache_read_discount)) * price_in_per_m / 1e6
    return in_cost + out_tokens * price_out_per_m / 1e6


def concurrency(rps, latency_s):
    """Little's law: requests in flight L = arrival rate * time in system."""
    return rps * latency_s


def kv_cache_bytes(layers, kv_heads, head_dim, seq_len, batch=1, bytes_per_value=2):
    """KV cache = 2 (K and V) * layers * kv_heads * head_dim * tokens * batch * bytes."""
    return 2 * layers * kv_heads * head_dim * seq_len * batch * bytes_per_value


def gpus_needed(rps, avg_out_tokens, tokens_per_sec_per_gpu, utilization=0.6):
    """Decode-bound estimate. tokens_per_sec_per_gpu is aggregate throughput with batching."""
    demand = rps * avg_out_tokens
    return math.ceil(demand / (tokens_per_sec_per_gpu * utilization))


def vector_storage_bytes(docs, chunks_per_doc, dims, bytes_per_dim=4, overhead=1.5):
    """Raw vectors times an index overhead factor (graph links, metadata)."""
    return docs * chunks_per_doc * dims * bytes_per_dim * overhead


def human_bytes(n):
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if n < 1024 or unit == "PB":
            return f"{n:.1f} {unit}"
        n /= 1024


def main(argv=None):
    p = argparse.ArgumentParser(prog="llm_capacity")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("cost")
    c.add_argument("--in-tokens", type=float, required=True)
    c.add_argument("--out-tokens", type=float, required=True)
    c.add_argument("--price-in", type=float, required=True, help="USD per 1M input tokens")
    c.add_argument("--price-out", type=float, required=True, help="USD per 1M output tokens")
    c.add_argument("--cached", type=float, default=0.0, help="fraction of input served from cache")
    c.add_argument("--requests-per-day", type=float, default=0)

    k = sub.add_parser("kv")
    k.add_argument("--layers", type=int, required=True)
    k.add_argument("--kv-heads", type=int, required=True)
    k.add_argument("--head-dim", type=int, required=True)
    k.add_argument("--seq", type=int, required=True)
    k.add_argument("--batch", type=int, default=1)

    g = sub.add_parser("gpus")
    g.add_argument("--rps", type=float, required=True)
    g.add_argument("--out-tokens", type=float, required=True)
    g.add_argument("--tps-per-gpu", type=float, required=True)
    g.add_argument("--util", type=float, default=0.6)

    v = sub.add_parser("vectors")
    v.add_argument("--docs", type=float, required=True)
    v.add_argument("--chunks", type=float, required=True)
    v.add_argument("--dims", type=int, required=True)

    a = p.parse_args(argv)
    if a.cmd == "cost":
        per = request_cost(a.in_tokens, a.out_tokens, a.price_in, a.price_out, a.cached)
        print(f"per request: ${per:.6f}")
        if a.requests_per_day:
            print(f"per month:   ${per * a.requests_per_day * 30:,.2f}")
    elif a.cmd == "kv":
        print("KV cache:", human_bytes(kv_cache_bytes(a.layers, a.kv_heads, a.head_dim, a.seq, a.batch)))
    elif a.cmd == "gpus":
        print("GPUs needed:", gpus_needed(a.rps, a.out_tokens, a.tps_per_gpu, a.util))
    else:
        print("index size:", human_bytes(vector_storage_bytes(a.docs, a.chunks, a.dims)))


if __name__ == "__main__":
    main()
