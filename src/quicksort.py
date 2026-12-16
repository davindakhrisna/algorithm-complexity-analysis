from typing import Dict, List, Tuple

Transaction = Tuple[int, float]


def partition_lomuto(arr: List[Transaction], low: int, high: int) -> Tuple[int, int]:
    pivot_amount = arr[high][1]
    i = low - 1
    comparisons = 0

    for j in range(low, high):
        comparisons += 1
        if arr[j][1] <= pivot_amount:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1, comparisons


def quicksort_recursive(arr: List[Transaction]) -> Dict[str, int]:
    metrics = {"comparisons": 0, "max_depth": 0}
    if len(arr) <= 1:
        return metrics

    def _sort(low: int, high: int, depth: int) -> None:
        if depth > metrics["max_depth"]:
            metrics["max_depth"] = depth
        if low < high:
            pivot_idx, comps = partition_lomuto(arr, low, high)
            metrics["comparisons"] += comps
            _sort(low, pivot_idx - 1, depth + 1)
            _sort(pivot_idx + 1, high, depth + 1)

    _sort(0, len(arr) - 1, 1)
    return metrics

def quicksort_iterative(arr: List[Transaction]) -> Dict[str, int]:
    metrics = {"comparisons": 0, "max_stack_size": 0}

    if len(arr) <= 1:
        return metrics

    stack: List[Tuple[int, int]] = [(0, len(arr) - 1)]

    while stack:
        if len(stack) > metrics["max_stack_size"]:
            metrics["max_stack_size"] = len(stack)

        low, high = stack.pop()

        if low < high:
            pivot_idx, comps = partition_lomuto(arr, low, high)
            metrics["comparisons"] += comps

            if pivot_idx - 1 > low:
                stack.append((low, pivot_idx - 1))

            if pivot_idx + 1 < high:
                stack.append((pivot_idx + 1, high))

    return metrics
