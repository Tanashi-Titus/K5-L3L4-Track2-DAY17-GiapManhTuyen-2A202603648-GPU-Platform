"""Measure a two-rank CPU Gloo all-reduce and compare it with a ring estimate.

Run from the repository root with the configured Miniconda Python:
    python submission/bonus/gloo_allreduce.py
The output is written to results/bonus/gloo_allreduce.json.
"""
from __future__ import annotations

import argparse
import json
import socket
import statistics
import time
from pathlib import Path

import torch
import torch.distributed as dist
import torch.multiprocessing as mp


def _worker(rank: int, world_size: int, init_method: str, elements: int,
            iterations: int, trials: int, output: str) -> None:
    dist.init_process_group("gloo", init_method=init_method,
                            rank=rank, world_size=world_size)
    tensor = torch.ones(elements, dtype=torch.float32)
    broadcast_ms: list[float] = []
    allreduce_ms: list[float] = []

    # Warm up connection establishment and allocator paths before timing.
    for _ in range(5):
        dist.broadcast(tensor, src=0)
        dist.all_reduce(tensor, op=dist.ReduceOp.SUM)
    dist.barrier()

    for _ in range(trials):
        tensor.fill_(1.0 if rank == 0 else 0.0)
        dist.barrier()
        start = time.perf_counter()
        for _ in range(iterations):
            dist.broadcast(tensor, src=0)
        broadcast_elapsed = time.perf_counter() - start

        tensor.fill_(float(rank + 1))
        dist.barrier()
        start = time.perf_counter()
        for _ in range(iterations):
            dist.all_reduce(tensor, op=dist.ReduceOp.SUM)
        allreduce_elapsed = time.perf_counter() - start

        elapsed = torch.tensor([broadcast_elapsed, allreduce_elapsed], dtype=torch.float64)
        dist.all_reduce(elapsed, op=dist.ReduceOp.MAX)
        if rank == 0:
            broadcast_ms.append(float(elapsed[0]) * 1000 / iterations)
            allreduce_ms.append(float(elapsed[1]) * 1000 / iterations)

    if rank == 0:
        size_bytes = elements * torch.tensor([], dtype=torch.float32).element_size()
        bcast_s = statistics.median(broadcast_ms) / 1000
        bandwidth_Bps = size_bytes / bcast_s
        factor = 2 * (world_size - 1) / world_size
        predicted_ms = factor * size_bytes / bandwidth_Bps * 1000
        measured_ms = statistics.median(allreduce_ms)
        result = {
            "backend": "gloo",
            "device": "cpu",
            "world_size": world_size,
            "payload_bytes": size_bytes,
            "iterations_per_trial": iterations,
            "trials": trials,
            "broadcast_median_ms": statistics.median(broadcast_ms),
            "effective_one_way_bandwidth_MB_s": bandwidth_Bps / 1_000_000,
            "ring_factor": factor,
            "ring_predicted_allreduce_ms": predicted_ms,
            "measured_allreduce_median_ms": measured_ms,
            "measured_over_prediction": measured_ms / predicted_ms,
            "allreduce_sum_value_after_iterations": float(tensor[0]),
            "torch": torch.__version__,
        }
        out = Path(output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
    dist.destroy_process_group()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size-mib", type=int, default=4)
    parser.add_argument("--iterations", type=int, default=40)
    parser.add_argument("--trials", type=int, default=7)
    parser.add_argument("--output", default="results/bonus/gloo_allreduce.json")
    args = parser.parse_args()
    if args.size_mib < 1 or args.iterations < 1 or args.trials < 3:
        parser.error("size-mib and iterations must be positive; use at least 3 trials")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    init_method = f"tcp://127.0.0.1:{port}"
    mp.spawn(_worker, args=(2, init_method, args.size_mib * 1024 * 1024 // 4,
                            args.iterations, args.trials, args.output),
             nprocs=2, join=True)


if __name__ == "__main__":
    main()
