#pragma once

#include <complex>
#include <cstddef>
#include <string>
#include <vector>

#include "ivvq_sonar/signal_parameters.hpp"

namespace ivvq_sonar {

enum class WindowName {
    Rectangular,
    Hann,
};

struct ComplexLfmChirp {
    std::vector<double> time;
    std::vector<std::complex<double>> samples;
    SignalParameters parameters;
    WindowName window;
    bool baseband;
    std::string kind;
};

struct RealLfmChirp {
    std::vector<double> time;
    std::vector<double> samples;
    SignalParameters parameters;
    WindowName window;
    bool baseband;
    std::string kind;
};

std::vector<double> window_values(WindowName name, std::size_t n_samples);

ComplexLfmChirp generate_lfm_chirp(const SignalParameters& parameters,
                                   WindowName window = WindowName::Rectangular,
                                   bool baseband = true);

RealLfmChirp generate_real_lfm_chirp(const SignalParameters& parameters,
                                     WindowName window = WindowName::Rectangular);

}  // namespace ivvq_sonar
