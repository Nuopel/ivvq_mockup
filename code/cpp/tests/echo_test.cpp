#include <cmath>
#include <complex>
#include <vector>

#include <gtest/gtest.h>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/geometry.hpp"
#include "ivvq_sonar/propagation.hpp"

namespace {

bool near(double a, double b, double eps = 1e-9) {
    return std::abs(a - b) <= eps;
}

}  // namespace

TEST(EchoTest, SimulatedEchoStartsAtExpectedSampleDelay) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 15.0}, 1.0},
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 0.5},
    };

    const auto echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.0, 2026U);

    const std::size_t expected_first = static_cast<std::size_t>(std::llround((2.0 * 15.0 / params.sound_speed()) * params.sample_rate()));
    const std::size_t expected_second = static_cast<std::size_t>(std::llround((2.0 * 20.0 / params.sound_speed()) * params.sample_rate()));
    const std::size_t expected_length = chirp.samples.size() + expected_second;

    EXPECT_EQ(echo.samples.size(), expected_length);
    EXPECT_EQ(echo.target_echoes.size(), 2U);
    EXPECT_TRUE(near(echo.target_echoes[0].range, 15.0));
    EXPECT_TRUE(near(echo.target_echoes[1].range, 20.0));
    EXPECT_EQ(echo.target_echoes[0].sample_index, expected_first);
    EXPECT_EQ(echo.target_echoes[1].sample_index, expected_second);
    EXPECT_TRUE(std::abs(echo.samples[expected_first]) > 0.0);
    EXPECT_TRUE(std::abs(echo.samples[expected_second]) > 0.0);
    EXPECT_TRUE(near(ivvq_sonar::two_way_delay(sonar, targets[0], params.sound_speed()), 2.0 * 15.0 / params.sound_speed()));
}

TEST(EchoTest, SeededNoiseIsDeterministic) {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 15.0}, 1.0},
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 0.5},
    };

    const auto noisy_a = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.02, 1234U);
    const auto noisy_b = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.02, 1234U);
    EXPECT_EQ(noisy_a.samples, noisy_b.samples);
}
