#include <chrono>
#include <complex>
#include <iostream>
#include <vector>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/processing.hpp"

namespace {

double max_abs_difference(const std::vector<std::complex<double>>& a,
                          const std::vector<std::complex<double>>& b) {
    double max_diff = 0.0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        const double diff = std::abs(a[i] - b[i]);
        if (diff > max_diff) {
            max_diff = diff;
        }
    }
    return max_diff;
}

template <typename Callable>
double benchmark_microseconds(Callable&& callable, std::size_t iterations) {
    const auto start = std::chrono::steady_clock::now();
    for (std::size_t i = 0; i < iterations; ++i) {
        (void)callable();
    }
    const auto stop = std::chrono::steady_clock::now();
    const auto elapsed = std::chrono::duration_cast<std::chrono::microseconds>(stop - start);
    return static_cast<double>(elapsed.count()) / static_cast<double>(iterations);
}

}  // namespace

int main() {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 15.0}, 1.0},
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 0.7},
        {ivvq_sonar::Position{0.0, 0.0, 25.0}, 0.4},
    };

    const auto echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.0);

    const auto direct = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Direct);
    const auto optimized = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Optimized);
    const auto fft = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Fft);

    const std::size_t iterations = 10;
    const double direct_us = benchmark_microseconds([&]() {
        return ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Direct);
    }, iterations);
    const double optimized_us = benchmark_microseconds([&]() {
        return ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Optimized);
    }, iterations);
    const double fft_us = benchmark_microseconds([&]() {
        return ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Fft);
    }, iterations);

    std::cout << "WBS4.9 - Correlation backends benchmark\n";
    std::cout << "direct peak range:     " << direct.peak_range << " m\n";
    std::cout << "optimized peak range:  " << optimized.peak_range << " m\n";
    std::cout << "fft peak range:        " << fft.peak_range << " m\n";
    std::cout << "direct time:           " << direct_us << " us\n";
    std::cout << "optimized time:        " << optimized_us << " us\n";
    std::cout << "fft time:              " << fft_us << " us\n";
    std::cout << "max diff optimized:    " << max_abs_difference(direct.samples, optimized.samples) << '\n';
    std::cout << "max diff fft:          " << max_abs_difference(direct.samples, fft.samples) << '\n';
    return 0;
}
