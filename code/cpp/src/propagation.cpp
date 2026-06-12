#include "ivvq_sonar/propagation.hpp"

#include <cmath>
#include <complex>
#include <cstdint>
#include <random>
#include <stdexcept>
#include <utility>

namespace ivvq_sonar {

namespace {

std::vector<std::complex<double>> make_zero_samples(std::size_t n_samples) {
    return std::vector<std::complex<double>>(n_samples, std::complex<double>{0.0, 0.0});
}

}  // namespace

double spreading_amplitude(double range_m, SpreadingModel model) noexcept {
    if (model == SpreadingModel::None) {
        return 1.0;
    }
    if (range_m <= 0.0) {
        return 1.0;
    }
    return 1.0 / (range_m * range_m);
}

FreeFieldEcho simulate_free_field_echoes(const ComplexLfmChirp& chirp,
                                         const Position& sonar_position,
                                         const std::vector<PointTarget>& targets,
                                         SpreadingModel spreading_model,
                                         double noise_std,
                                         std::optional<std::uint32_t> seed) {
    if (chirp.samples.empty()) {
        throw std::invalid_argument("chirp.samples must not be empty.");
    }
    if (noise_std < 0.0) {
        throw std::invalid_argument("noise_std must be non-negative.");
    }
    if (targets.empty()) {
        throw std::invalid_argument("targets must not be empty.");
    }

    const std::size_t n_samples = chirp.samples.size();
    const double sample_rate = chirp.parameters.sample_rate();
    std::vector<TargetEcho> target_echoes;
    target_echoes.reserve(targets.size());

    std::size_t max_sample_index = 0U;
    for (const auto& target : targets) {
        const double range = distance(sonar_position, target.position);
        const double delay = two_way_delay_from_range(range, chirp.parameters.sound_speed());
        const std::size_t sample_index = static_cast<std::size_t>(std::llround(delay * sample_rate));
        if (sample_index > max_sample_index) {
            max_sample_index = sample_index;
        }
        const double amplitude = target.reflectivity * spreading_amplitude(range, spreading_model);
        target_echoes.push_back(TargetEcho{
            target,
            range,
            delay,
            sample_index,
            amplitude,
        });
    }

    const std::size_t echo_length = n_samples + max_sample_index;
    std::vector<std::complex<double>> samples = make_zero_samples(echo_length);

    for (const auto& target_echo : target_echoes) {
        const std::size_t sample_index = target_echo.sample_index;
        const double amplitude = target_echo.amplitude;
        for (std::size_t i = 0; i < n_samples; ++i) {
            samples[i + sample_index] += amplitude * chirp.samples[i];
        }
    }

    if (noise_std > 0.0) {
        std::mt19937 rng(seed.has_value() ? *seed : 5489U);
        std::normal_distribution<double> normal(0.0, noise_std);
        for (auto& sample : samples) {
            sample += std::complex<double>{normal(rng), normal(rng)};
        }
    }

    std::vector<double> time = chirp.time;
    if (time.size() != n_samples) {
        time.resize(n_samples);
        for (std::size_t i = 0; i < n_samples; ++i) {
            time[i] = static_cast<double>(i) / sample_rate;
        }
    }

    return FreeFieldEcho{
        std::move(time),
        std::move(samples),
        std::move(target_echoes),
        spreading_model,
        noise_std,
        "free_field_echo",
    };
}

}  // namespace ivvq_sonar
