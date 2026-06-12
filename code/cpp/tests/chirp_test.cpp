#include <cmath>
#include <complex>
#include <stdexcept>

#include <gtest/gtest.h>

#include "ivvq_sonar/chirp.hpp"

namespace {

bool near(double a, double b, double eps = 1e-12) {
    return std::abs(a - b) <= eps;
}

}  // namespace

TEST(ChirpTest, SignalParametersExposeDerivedQuantities) {
    const ivvq_sonar::SignalParameters params(1500.0, 100000.0, 25000.0, 10000.0, 0.01);
    EXPECT_NEAR(params.wavelength(), 1500.0 / 25000.0, 1e-12);
    EXPECT_EQ(params.n_samples(), 1000U);
    EXPECT_NEAR(params.range_resolution(), 1500.0 / (2.0 * 10000.0), 1e-12);
    EXPECT_NEAR(params.processing_gain_db(), 10.0 * std::log10(10000.0 * 0.01), 1e-12);
}

TEST(ChirpTest, WindowValuesSupportRectangularAndHann) {
    const auto rectangular = ivvq_sonar::window_values(ivvq_sonar::WindowName::Rectangular, 4);
    const auto hann = ivvq_sonar::window_values(ivvq_sonar::WindowName::Hann, 4);
    EXPECT_EQ(rectangular.size(), 4U);
    EXPECT_NEAR(rectangular[0], 1.0, 1e-12);
    EXPECT_NEAR(rectangular[3], 1.0, 1e-12);
    EXPECT_NEAR(hann[0], 0.0, 1e-12);
    EXPECT_NEAR(hann[3], 0.0, 1e-12);
}

TEST(ChirpTest, GenerateComplexChirpMatchesLengthAndAmplitude) {
    const ivvq_sonar::SignalParameters params(1500.0, 100000.0, 25000.0, 10000.0, 0.01);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    EXPECT_EQ(chirp.samples.size(), params.n_samples());
    for (const auto& sample : chirp.samples) {
        EXPECT_NEAR(std::abs(sample), 1.0, 1e-12);
    }
}

TEST(ChirpTest, RejectsPassbandNyquistViolation) {
    const ivvq_sonar::SignalParameters params(1500.0, 60000.0, 28000.0, 10000.0, 0.01);
    EXPECT_THROW((void)ivvq_sonar::generate_lfm_chirp(params, ivvq_sonar::WindowName::Rectangular, false),
                 std::invalid_argument);
}

TEST(ChirpTest, GenerateRealPassbandChirpMatchesLength) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.01);
    const auto chirp = ivvq_sonar::generate_real_lfm_chirp(params, ivvq_sonar::WindowName::Hann);
    EXPECT_EQ(chirp.samples.size(), params.n_samples());
    EXPECT_TRUE(near(chirp.samples.front(), 0.0));
    EXPECT_TRUE(near(chirp.samples.back(), 0.0));
}
