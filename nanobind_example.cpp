// nanobind_example.cpp
// Compiled with nanobind
#include <nanobind/nanobind.h>
#include <nanobind/stl/string.h>
#include <nanobind/ndarray.h>
#include <vector>
#include <cmath>
#include <string>

namespace nb = nanobind;
using namespace nb::literals;

// A simple function
double add(double a, double b) {
    return a + b;
}

// A function that takes and returns a numpy array (using nb::ndarray)
nb::ndarray<nb::numpy, double, nb::shape<-1>> scale_array(
        nb::ndarray<nb::numpy, const double, nb::shape<-1>> input, double factor) {
    size_t n = input.shape(0);
    double *result = new double[n];
    const double *ptr = input.data();
    for (size_t i = 0; i < n; i++) {
        result[i] = ptr[i] * factor;
    }
    
    size_t shape[1] = { n };
    nb::capsule deleter(result, [](void *p) noexcept { delete[] static_cast<double *>(p); });
    return nb::ndarray<nb::numpy, double, nb::shape<-1>>(result, 1, shape, deleter);
}

// A simple class
class Integrator {
    double a_, b_;
    int n_;
public:
    Integrator(double a, double b, int n) : a_(a), b_(b), n_(n) {}
    
    double trapezoid(nb::object func) {
        double h = (b_ - a_) / n_;
        double sum = 0.5 * (nb::cast<double>(func(a_)) + nb::cast<double>(func(b_)));
        for (int i = 1; i < n_; i++) {
            sum += nb::cast<double>(func(a_ + i * h));
        }
        return sum * h;
    }
    
    std::string describe() const {
        return "Integrator(a=" + std::to_string(a_) + ", b=" + std::to_string(b_) 
               + ", n=" + std::to_string(n_) + ")";
    }
    
    double get_a() const { return a_; }
    double get_b() const { return b_; }
    int get_n() const { return n_; }
};

NB_MODULE(nanobind_example, m) {
    m.doc() = "nanobind example module";
    
    m.def("add", &add, "a"_a, "b"_a);
    
    m.def("scale_array", &scale_array, "input"_a, "factor"_a);
    
    nb::class_<Integrator>(m, "Integrator")
        .def(nb::init<double, double, int>(),
             "a"_a, "b"_a, "n"_a = 1000)
        .def("trapezoid", &Integrator::trapezoid, "func"_a)
        .def("describe", &Integrator::describe)
        .def_prop_ro("a", &Integrator::get_a)
        .def_prop_ro("b", &Integrator::get_b)
        .def_prop_ro("n", &Integrator::get_n)
        .def("__repr__", &Integrator::describe);
}
