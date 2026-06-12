#include "ivvq_sonar/geometry.hpp"

#include <cmath>
#include <stdexcept>

namespace ivvq_sonar {

double distance(const Position& a, const Position& b) noexcept {
    const double dx = a.x - b.x;
    const double dy = a.y - b.y;
    const double dz = a.z - b.z;
    return std::sqrt(dx * dx + dy * dy + dz * dz);
}

double two_way_delay_from_range(double range_m, double sound_speed) noexcept {
    return 2.0 * range_m / sound_speed;
}

double two_way_delay(const Position& sonar_position,
                     const PointTarget& target,
                     double sound_speed) noexcept {
    return two_way_delay_from_range(distance(sonar_position, target.position), sound_speed);
}

}  // namespace ivvq_sonar
