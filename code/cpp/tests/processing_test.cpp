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

}  // namespace

TEST(ProcessingTest, DetectsCleanPeakAtExpectedRange) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 1.0},
    };

    const auto clean_echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.0);
    const auto clean_compression = ivvq_sonar::range_compress(clean_echo, chirp);
    const auto clean_detection = ivvq_sonar::detect_strongest_peak(clean_compression, 0.0);

    const std::size_t expected_index = static_cast<std::size_t>(std::llround((2.0 * 20.0 / params.sound_speed()) * params.sample_rate()));
    const std::size_t expected_compression_length = clean_echo.samples.size() - chirp.samples.size() + 1U;

    EXPECT_EQ(clean_compression.samples.size(), expected_compression_length);
    EXPECT_TRUE(clean_detection.detected);
    EXPECT_EQ(clean_detection.peak_index, expected_index);
    EXPECT_TRUE(near(clean_detection.peak_range, 20.0, 0.02));
}

TEST(ProcessingTest, DetectsNoisyPeakAndSupportsThresholding) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 1.0},
    };

    const auto noisy_echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.01, 2026U);
    const auto noisy_compression = ivvq_sonar::range_compress(noisy_echo, chirp);
    const auto noisy_detection = ivvq_sonar::detect_strongest_peak(noisy_compression, 0.0);
    EXPECT_TRUE(noisy_detection.detected);
    EXPECT_TRUE(near(noisy_detection.peak_range, 20.0, 0.05));

    const auto rejected = ivvq_sonar::detect_strongest_peak(noisy_compression, noisy_compression.peak_magnitude + 1.0);
    EXPECT_FALSE(rejected.detected);
}
