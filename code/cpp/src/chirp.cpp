#include "ivvq_sonar/chirp.hpp"

#include <algorithm>
#include <cmath>
#include <complex>
#include <stdexcept>

namespace ivvq_sonar {

namespace {

constexpr double kPi = 3.141592653589793238462643383279502884;

std::vector<double> make_time_axis(std::size_t n_samples, double sample_rate) {
    std::vector<double> time(n_samples);
    for (std::size_t i = 0; i < n_samples; ++i) {
        time[i] = static_cast<double>(i) / sample_rate;
    }
    return time;
}

}  // namespace

std::vector<double> window_values(WindowName name, std::size_t n_samples) {
    if (name == WindowName::Rectangular) {
        return std::vector<double>(n_samples, 1.0);
    }

    if (name == WindowName::Hann) {
        std::vector<double> window(n_samples, 0.0);
        if (n_samples == 0) {
            return window;
        }
        if (n_samples == 1) {
            window[0] = 1.0;
            return window;
        }
        for (std::size_t i = 0; i < n_samples; ++i) {
            window[i] = 0.5 - 0.5 * std::cos((2.0 * kPi * static_cast<double>(i)) / static_cast<double>(n_samples - 1));
        }
        return window;
    }

    throw std::invalid_argument("Unsupported window name.");
}

ComplexLfmChirp generate_lfm_chirp(const SignalParameters& parameters, WindowName window, bool baseband) {
    const std::size_t n_samples = parameters.n_samples();
    if (n_samples < 2) {
        throw std::invalid_argument("The chirp duration and sample rate must produce at least two samples.");
    }

    if (!baseband) {
        const double highest_frequency = parameters.carrier_frequency() + 0.5 * parameters.bandwidth();
        if (highest_frequency >= 0.5 * parameters.sample_rate()) {
            throw std::invalid_argument("The passband chirp exceeds the Nyquist frequency.");
        }
    }

    const std::vector<double> time = make_time_axis(n_samples, parameters.sample_rate());
    const double slope = parameters.bandwidth() / parameters.duration();
    double start_frequency = -0.5 * parameters.bandwidth();
    if (!baseband) {
        start_frequency += parameters.carrier_frequency();
    }

    const std::vector<double> window_values_vec = window_values(window, n_samples);
    std::vector<std::complex<double>> samples(n_samples);
    for (std::size_t i = 0; i < n_samples; ++i) {
        const double phase = 2.0 * kPi * (start_frequency * time[i] + 0.5 * slope * time[i] * time[i]);
        samples[i] = std::exp(std::complex<double>(0.0, phase)) * window_values_vec[i];
    }

    return ComplexLfmChirp{
        time,
        samples,
        parameters,
        window,
        baseband,
        baseband ? std::string("complex_baseband") : std::string("complex_passband"),
    };
}

RealLfmChirp generate_real_lfm_chirp(const SignalParameters& parameters, WindowName window) {
    const std::size_t n_samples = parameters.n_samples();
    if (n_samples < 2) {
        throw std::invalid_argument("The chirp duration and sample rate must produce at least two samples.");
    }

    const double highest_frequency = parameters.carrier_frequency() + 0.5 * parameters.bandwidth();
    if (highest_frequency >= 0.5 * parameters.sample_rate()) {
        throw std::invalid_argument("The real passband chirp exceeds the Nyquist frequency.");
    }

    const std::vector<double> time = make_time_axis(n_samples, parameters.sample_rate());
    const double slope = parameters.bandwidth() / parameters.duration();
    const double start_frequency = parameters.carrier_frequency() - 0.5 * parameters.bandwidth();
    const std::vector<double> window_values_vec = window_values(window, n_samples);
    std::vector<double> samples(n_samples);
    for (std::size_t i = 0; i < n_samples; ++i) {
        const double phase = 2.0 * kPi * (start_frequency * time[i] + 0.5 * slope * time[i] * time[i]);
        samples[i] = std::cos(phase) * window_values_vec[i];
    }

    return RealLfmChirp{
        time,
        samples,
        parameters,
        window,
        false,
        "real_passband",
    };
}

}  // namespace ivvq_sonar
