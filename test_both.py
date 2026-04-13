#!/usr/bin/env python3
"""Test and compare pybind11 vs nanobind modules."""

import sys
import os
import time
import math
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

import pybind_example as pb
import nanobind_example as nb

print("=" * 60)
print("Testing pybind11 module")
print("=" * 60)

# Test basic function
print(f"add(3.0, 4.5) = {pb.add(3.0, 4.5)}")

# Test numpy array
arr = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
result = pb.scale_array(arr, 2.5)
print(f"scale_array({arr}, 2.5) = {result}")

# Test class
integ = pb.Integrator(0.0, math.pi, 10000)
print(f"Integrator: {integ}")
result_sin = integ.trapezoid(math.sin)
print(f"∫ sin(x) dx from 0 to π = {result_sin:.10f} (exact: 2.0)")

print()
print("=" * 60)
print("Testing nanobind module")
print("=" * 60)

# Test basic function
print(f"add(3.0, 4.5) = {nb.add(3.0, 4.5)}")

# Test numpy array
result = nb.scale_array(arr, 2.5)
print(f"scale_array({arr}, 2.5) = {result}")

# Test class
integ = nb.Integrator(0.0, math.pi, 10000)
print(f"Integrator: {integ}")
result_sin = integ.trapezoid(math.sin)
print(f"∫ sin(x) dx from 0 to π = {result_sin:.10f} (exact: 2.0)")

# Benchmark: function call overhead
print()
print("=" * 60)
print("Benchmark: function call overhead (1M calls)")
print("=" * 60)

N = 1_000_000

start = time.perf_counter()
for _ in range(N):
    pb.add(1.0, 2.0)
pb_time = time.perf_counter() - start

start = time.perf_counter()
for _ in range(N):
    nb.add(1.0, 2.0)
nb_time = time.perf_counter() - start

print(f"pybind11: {pb_time:.3f}s ({pb_time/N*1e6:.2f} µs/call)")
print(f"nanobind: {nb_time:.3f}s ({nb_time/N*1e6:.2f} µs/call)")
print(f"nanobind is {pb_time/nb_time:.2f}x faster in call overhead")

# Benchmark: numpy array operations
print()
print("=" * 60)
print("Benchmark: numpy array (size 100k, 1000 calls)")
print("=" * 60)

big_arr = np.random.randn(100_000)
N2 = 1000

start = time.perf_counter()
for _ in range(N2):
    pb.scale_array(big_arr, 2.5)
pb_time2 = time.perf_counter() - start

start = time.perf_counter()
for _ in range(N2):
    nb.scale_array(big_arr, 2.5)
nb_time2 = time.perf_counter() - start

print(f"pybind11: {pb_time2:.3f}s")
print(f"nanobind: {nb_time2:.3f}s")
print(f"nanobind is {pb_time2/nb_time2:.2f}x faster for array ops")

# File sizes
print()
print("=" * 60)
print("Binary sizes")
print("=" * 60)
for name in ['pybind_example', 'nanobind_example']:
    for f in os.listdir(os.path.dirname(__file__)):
        if f.startswith(name) and f.endswith('.so'):
            size = os.path.getsize(os.path.join(os.path.dirname(__file__), f))
            print(f"{name}: {size / 1024:.0f} KB")
