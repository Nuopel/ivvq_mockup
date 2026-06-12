#include <iostream>
#include <vector>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/geometry.hpp"
#include "ivvq_sonar/propagation.hpp"

int main() {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto chirp = ivvq_sonar::generate_lfm_chirp(params);
    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 15.0}, 1.0},
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 0.7},
        {ivvq_sonar::Position{0.0, 0.0, 25.0}, 0.4},
    };

    const auto echo = ivvq_sonar::simulate_free_field_echoes(chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.01, 2026U);

    std::cout << "WBS4.5 - Echo simulation\n";
    std::cout << "kind: " << echo.kind << '\n';
    std::cout << "targets: " << echo.target_echoes.size() << '\n';
    for (std::size_t i = 0; i < echo.target_echoes.size(); ++i) {
        const auto& info = echo.target_echoes[i];
        std::cout << "target " << i + 1 << ": range=" << info.range
                  << " m delay=" << info.delay
                  << " s sample=" << info.sample_index
                  << " amplitude=" << info.amplitude << '\n';
    }
    std::cout << "first echo sample magnitude: " << std::abs(echo.samples.front()) << '\n';
    return 0;
}
