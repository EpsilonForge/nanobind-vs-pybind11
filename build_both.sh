#!/bin/bash
# build_both.sh - Build both pybind11 and nanobind examples
set -e

PYTHON="/home/martin/Desktop/matecdev/.venv/bin/python"
DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=== Building pybind11 example ==="
PYBIND_INCLUDES=$($PYTHON -m pybind11 --includes)
PYTHON_EXT_SUFFIX=$($PYTHON -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")

c++ -O2 -shared -std=c++17 -fPIC \
    $PYBIND_INCLUDES \
    "$DIR/pybind_example.cpp" \
    -o "$DIR/pybind_example${PYTHON_EXT_SUFFIX}"

echo "Built pybind_example${PYTHON_EXT_SUFFIX}"
ls -lh "$DIR/pybind_example${PYTHON_EXT_SUFFIX}"

echo ""
echo "=== Building nanobind example ==="
NB_DIR=$($PYTHON -c "import nanobind; print(nanobind.cmake_dir())")
NB_INCLUDE=$($PYTHON -c "import nanobind; print(nanobind.include_dir())")
PYTHON_INCLUDE=$($PYTHON -c "import sysconfig; print(sysconfig.get_path('include'))")
PYTHON_LIB=$($PYTHON -c "import sysconfig; print(sysconfig.get_config_var('LIBDIR'))")

# nanobind needs its source file compiled alongside
NB_SRC=$($PYTHON -c "
import nanobind, os
base = os.path.dirname(nanobind.__file__)
src = os.path.join(base, 'src')
# List source files
files = [os.path.join(src, f) for f in os.listdir(src) if f.endswith('.cpp')]
print(' '.join(files))
")

c++ -O2 -shared -std=c++17 -fPIC \
    -I"$NB_INCLUDE" \
    -I"$PYTHON_INCLUDE" \
    -DNB_SHARED \
    "$DIR/nanobind_example.cpp" \
    $NB_SRC \
    -L"$PYTHON_LIB" \
    -o "$DIR/nanobind_example${PYTHON_EXT_SUFFIX}"

echo "Built nanobind_example${PYTHON_EXT_SUFFIX}"
ls -lh "$DIR/nanobind_example${PYTHON_EXT_SUFFIX}"

echo ""
echo "=== File size comparison ==="
echo "pybind11: $(du -h "$DIR/pybind_example${PYTHON_EXT_SUFFIX}" | cut -f1)"
echo "nanobind: $(du -h "$DIR/nanobind_example${PYTHON_EXT_SUFFIX}" | cut -f1)"
