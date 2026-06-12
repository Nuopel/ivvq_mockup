#include <cmath>
#include <complex>
#include <limits>
#include <vector>

#include <gtest/gtest.h>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/processing.hpp"

namespace {

bool near(double a, double b, double eps = 1e-6) {
    return std::abs(a - b) <= eps;
}

double max_abs_difference(const std::vector<std::complex<double>>& a,
                          const std::vector<std::complex<double>>& b) {
    if (a.size() != b.size()) {
        return std::numeric_limits<double>::infinity();
    }
    double max_diff = 0.0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        const double diff = std::abs(a[i] - b[i]);
        if (diff > max_diff) {
            max_diff = diff;
        }
    }
    return max_diff;
}

}  // namespace

TEST(CorrelationBackendTest, BackendsReturnConsistentPeakRanges) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 1.0},
    };
    const auto echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.0);

    const auto direct = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Direct);
    const auto optimized = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Optimized);
    const auto fft = ivvq_sonar::range_compress(echo, chirp, ivvq_sonar::CorrelationBackend::Fft);

    EXPECT_TRUE(near(direct.peak_range, 20.0, 0.02));
    EXPECT_TRUE(near(optimized.peak_range, direct.peak_range, 1e-9));
    EXPECT_TRUE(near(fft.peak_range, direct.peak_range, 1e-9));
    EXPECT_LE(max_abs_difference(direct.samples, optimized.samples), 1e-9);
    EXPECT_LE(max_abs_difference(direct.samples, fft.samples), 1e-6);
}
