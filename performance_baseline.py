#!/usr/bin/env python3
"""Performance baseline measurement script."""

import time
import psutil
import os
from src.dynamic_kb.cli import main

def measure_performance():
    """Measure performance baseline for the current system."""

    # Memory usage before
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss / 1024 / 1024  # MB

    print("=== Performance Baseline Measurement ===")
    print(f"Memory Before: {mem_before:.2f} MB")

    # Time execution
    start_time = time.time()
    try:
        result = main('artificial intelligence', ['history', 'applications'], 'master')
        end_time = time.time()
        execution_time = end_time - start_time

        # Memory usage after
        mem_after = process.memory_info().rss / 1024 / 1024  # MB

        print("\nExecution Results:")
        print(f"Execution Time: {execution_time:.2f} seconds")
        print(f"Memory Before: {mem_before:.2f} MB")
        print(f"Memory After: {mem_after:.2f} MB")
        print(f"Memory Delta: {mem_after - mem_before:.2f} MB")

        # Analyze result structure
        print("\nData Analysis:")
        core_entries = len(result.get("core_layer", {}).get("entries", {}))
        dynamic_entries = len(result.get("dynamic_layer", []))
        source_catalog = len(result.get("metadata_layer", {}).get("sources_catalog", {}))
        change_history = len(result.get("metadata_layer", {}).get("change_history", []))

        print(f"Core entries created: {core_entries}")
        print(f"Dynamic entries created: {dynamic_entries}")
        print(f"Sources cataloged: {source_catalog}")
        print(f"Change log entries: {change_history}")

        # Performance metrics
        print("\nPerformance Metrics:")
        if core_entries > 0:
            avg_time_per_core_entry = execution_time / core_entries
            print(f"Avg time per core entry: {avg_time_per_core_entry:.4f}s")
        if source_catalog > 0:
            avg_time_per_source = execution_time / source_catalog
            print(f"Avg time per source: {avg_time_per_source:.4f}s")

        return {
            'execution_time': execution_time,
            'memory_before': mem_before,
            'memory_after': mem_after,
            'memory_delta': mem_after - mem_before,
            'core_entries': core_entries,
            'dynamic_entries': dynamic_entries,
            'sources_cataloged': source_catalog,
            'change_log_entries': change_history
        }

    except Exception as e:
        print(f"Error during execution: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    results = measure_performance()
    if results:
        print("\n=== Baseline Results Summary ===")
        print(f"Execution Time: {results['execution_time']:.2f}s")
        print(f"Memory Usage: {results['memory_delta']:.2f}MB")
        print(f"Core Entries: {results['core_entries']}")
        print(f"Dynamic Entries: {results['dynamic_entries']}")
        print(f"Sources Processed: {results['sources_cataloged']}")
