#pragma once

#include <cstddef>

namespace ivvq_sonar {

struct Position {
    double x;
    double y;
    double z;
};

struct PointTarget {
    Position position;
    double reflectivity;
};

double distance(const Position& a, const Position& b) noexcept;
double two_way_delay_from_range(double range_m, double sound_speed) noexcept;
double two_way_delay(const Position& sonar_position,
                     const PointTarget& target,
                     double sound_speed) noexcept;

}  // namespace ivvq_sonar
