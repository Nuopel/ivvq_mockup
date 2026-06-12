#include "ivvq_sonar/signal_parameters.hpp"

#include <cmath>
#include <stdexcept>

namespace ivvq_sonar {

SignalParameters::SignalParameters(double sound_speed,
                                   double sample_rate,
                                   double carrier_frequency,
                                   double bandwidth,
                                   double duration)
    : sound_speed_(sound_speed),
      sample_rate_(sample_rate),
      carrier_frequency_(carrier_frequency),
      bandwidth_(bandwidth),
      duration_(duration) {
    if (sound_speed_ <= 0.0) {
        throw std::invalid_argument("sound_speed must be strictly positive.");
    }
    if (sample_rate_ <= 0.0) {
        throw std::invalid_argument("sample_rate must be strictly positive.");
    }
    if (carrier_frequency_ <= 0.0) {
        throw std::invalid_argument("carrier_frequency must be strictly positive.");
    }
    if (bandwidth_ <= 0.0) {
        throw std::invalid_argument("bandwidth must be strictly positive.");
    }
    if (duration_ <= 0.0) {
        throw std::invalid_argument("duration must be strictly positive.");
    }
}

double SignalParameters::sound_speed() const noexcept {
    return sound_speed_;
}

double SignalParameters::sample_rate() const noexcept {
    return sample_rate_;
}

double SignalParameters::carrier_frequency() const noexcept {
    return carrier_frequency_;
}

double SignalParameters::bandwidth() const noexcept {
    return bandwidth_;
}

double SignalParameters::duration() const noexcept {
    return duration_;
}

double SignalParameters::wavelength() const noexcept {
    return sound_speed_ / carrier_frequency_;
}

std::size_t SignalParameters::n_samples() const {
    return static_cast<std::size_t>(std::llround(duration_ * sample_rate_));
}

double SignalParameters::range_resolution() const noexcept {
    return sound_speed_ / (2.0 * bandwidth_);
}

double SignalParameters::processing_gain_db() const noexcept {
    return 10.0 * std::log10(bandwidth_ * duration_);
}

}  // namespace ivvq_sonar
