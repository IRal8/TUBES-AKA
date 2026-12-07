import sys
import time
from typing import List, Dict, Tuple, Any

sys.setrecursionlimit(20000)


def knapsack_iterative(weights: List[int], values: List[float], capacity: int) -> Tuple[float, List[int], int]:
    n = len(weights)
    dp = [[0.0] * (capacity + 1) for _ in range(n + 1)]
    operations = 0

    for i in range(1, n + 1):
        w_i = weights[i - 1]
        v_i = values[i - 1]
        for w in range(capacity + 1):
            operations += 1
            if w_i <= w:
                include_val = v_i + dp[i - 1][w - w_i]
                exclude_val = dp[i - 1][w]
                dp[i][w] = include_val if include_val > exclude_val else exclude_val
            else:
                dp[i][w] = dp[i - 1][w]

    selected_indices: List[int] = []
    rem_w = capacity
    for i in range(n, 0, -1):
        if dp[i][rem_w] != dp[i - 1][rem_w]:
            selected_indices.append(i - 1)
            rem_w -= weights[i - 1]

    selected_indices.reverse()
    return round(dp[n][capacity], 4), selected_indices, operations


def knapsack_recursive(weights: List[int], values: List[float], capacity: int) -> Tuple[float, List[int], int]:
    n = len(weights)
    stride = capacity + 1
    memo = [-1.0] * ((n + 1) * stride)
    operations = 0

    def solve(i: int, rem_w: int) -> float:
        nonlocal operations
        operations += 1
        if i == 0 or rem_w == 0:
            return 0.0

        idx = i * stride + rem_w
        if memo[idx] != -1.0:
            return memo[idx]

        w_i = weights[i - 1]
        if w_i > rem_w:
            res = solve(i - 1, rem_w)
        else:
            exclude_val = solve(i - 1, rem_w)
            include_val = values[i - 1] + solve(i - 1, rem_w - w_i)
            res = include_val if include_val > exclude_val else exclude_val

        memo[idx] = res
        return res

    max_val = solve(n, capacity)

    selected_indices: List[int] = []
    rem_w = capacity
    for i in range(n, 0, -1):
        if rem_w <= 0:
            break
        curr_val = memo[i * stride + rem_w]
        prev_val = memo[(i - 1) * stride + rem_w] if (i - 1) > 0 else 0.0
        if abs(curr_val - prev_val) > 1e-9:
            selected_indices.append(i - 1)
            rem_w -= weights[i - 1]

    selected_indices.reverse()
    return round(max_val, 4), selected_indices, operations


def measure_execution(
    algo_type: str,
    weights: List[int],
    values: List[float],
    capacity: int,
    repeats: int = 3
) -> Dict[str, Any]:
    func = knapsack_iterative if algo_type == "Iteratif" else knapsack_recursive

    total_time = 0.0
    max_val = 0.0
    selected_indices: List[int] = []
    operations = 0

    for _ in range(repeats):
        start = time.perf_counter()
        max_val, selected_indices, operations = func(weights, values, capacity)
        end = time.perf_counter()
        total_time += (end - start)

    avg_time_sec = total_time / repeats
    return {
        "algorithm": algo_type,
        "time_ms": avg_time_sec * 1000.0,
        "time_us": avg_time_sec * 1_000_000.0,
        "max_rating": max_val,
        "selected_indices": selected_indices,
        "items_picked": len(selected_indices),
        "operations": operations,
    }
