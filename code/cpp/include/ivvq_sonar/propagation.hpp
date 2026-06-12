#pragma once

#include <complex>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/geometry.hpp"

namespace ivvq_sonar {

enum class SpreadingModel {
    None,
    InverseSquare,
};

struct TargetEcho {
    PointTarget target;
    double range;
    double delay;
    std::size_t sample_index;
    double amplitude;
};

struct FreeFieldEcho {
    std::vector<double> time;
    std::vector<std::complex<double>> samples;
    std::vector<TargetEcho> target_echoes;
    SpreadingModel spreading_model;
    double noise_std;
    std::string kind;
};

double spreading_amplitude(double range_m, SpreadingModel model) noexcept;

FreeFieldEcho simulate_free_field_echoes(const ComplexLfmChirp& chirp,
                                         const Position& sonar_position,
                                         const std::vector<PointTarget>& targets,
                                         SpreadingModel spreading_model = SpreadingModel::InverseSquare,
                                         double noise_std = 0.0,
                                         std::optional<std::uint32_t> seed = std::nullopt);

}  // namespace ivvq_sonar
