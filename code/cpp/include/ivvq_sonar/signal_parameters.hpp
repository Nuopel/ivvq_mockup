#pragma once

#include <cstddef>

namespace ivvq_sonar {

class SignalParameters {
public:
    SignalParameters(double sound_speed,
                     double sample_rate,
                     double carrier_frequency,
                     double bandwidth,
                     double duration);

    double sound_speed() const noexcept;
    double sample_rate() const noexcept;
    double carrier_frequency() const noexcept;
    double bandwidth() const noexcept;
    double duration() const noexcept;

    double wavelength() const noexcept;
    std::size_t n_samples() const;
    double range_resolution() const noexcept;
    double processing_gain_db() const noexcept;

private:
    double sound_speed_;
    double sample_rate_;
    double carrier_frequency_;
    double bandwidth_;
    double duration_;
};

}  // namespace ivvq_sonar
