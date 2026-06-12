#pragma once

#include <complex>
#include <cstddef>
#include <string>
#include <vector>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/propagation.hpp"

namespace ivvq_sonar {

enum class CorrelationBackend {
    Direct,
    Optimized,
    Fft,
};

struct RangeCompression {
    std::vector<double> delay;
    std::vector<double> range;
    std::vector<std::complex<double>> samples;
    std::size_t peak_index;
    double peak_delay;
    double peak_range;
    double peak_magnitude;
    std::string kind;
};

struct RangeDetection {
    bool detected;
    std::size_t peak_index;
    double peak_delay;
    double peak_range;
    double peak_magnitude;
    double threshold;
    std::string kind;
};

RangeCompression matched_filter(const FreeFieldEcho& echo,
                                const ComplexLfmChirp& chirp,
                                CorrelationBackend backend = CorrelationBackend::Direct);
RangeCompression range_compress(const FreeFieldEcho& echo,
                                const ComplexLfmChirp& chirp,
                                CorrelationBackend backend = CorrelationBackend::Direct);

RangeDetection detect_strongest_peak(const RangeCompression& compression, double threshold = 0.0);

}  // namespace ivvq_sonar
