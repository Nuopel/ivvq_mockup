#include "ivvq_sonar/signal_utils.hpp"

#include <cmath>
#include <complex>
#include <algorithm>
#include <stdexcept>

namespace ivvq_sonar {

namespace {

constexpr double kPi = 3.141592653589793238462643383279502884;

std::size_t next_power_of_two(std::size_t n) {
    std::size_t power = 1U;
    while (power < n) {
        power <<= 1U;
    }
    return power;
}

void fft(std::vector<std::complex<double>>& values, bool invert) {
    const std::size_t n = values.size();
    for (std::size_t i = 1, j = 0; i < n; ++i) {
        std::size_t bit = n >> 1U;
        for (; j & bit; bit >>= 1U) {
            j ^= bit;
        }
        j ^= bit;
        if (i < j) {
            std::swap(values[i], values[j]);
        }
    }

    for (std::size_t len = 2; len <= n; len <<= 1U) {
        const double angle = 2.0 * kPi / static_cast<double>(len) * (invert ? -1.0 : 1.0);
        const std::complex<double> wlen(std::cos(angle), std::sin(angle));
        for (std::size_t i = 0; i < n; i += len) {
            std::complex<double> w{1.0, 0.0};
            for (std::size_t j = 0; j < len / 2U; ++j) {
                const std::complex<double> u = values[i + j];
                const std::complex<double> v = values[i + j + len / 2U] * w;
                values[i + j] = u + v;
                values[i + j + len / 2U] = u - v;
                w *= wlen;
            }
        }
    }

    if (invert) {
        for (auto& value : values) {
            value /= static_cast<double>(n);
        }
    }
}

std::vector<std::complex<double>> lowpass_fft(const std::vector<std::complex<double>>& signal,
                                              double sample_rate,
                                              double cutoff_hz) {
    const std::size_t n = signal.size();
    const std::size_t fft_size = next_power_of_two(n);
    std::vector<std::complex<double>> spectrum(fft_size, std::complex<double>{0.0, 0.0});
    std::copy(signal.begin(), signal.end(), spectrum.begin());
    fft(spectrum, false);

    for (std::size_t i = 0; i < fft_size; ++i) {
        const double frequency_hz = (i <= fft_size / 2U)
            ? static_cast<double>(i) * sample_rate / static_cast<double>(fft_size)
            : -static_cast<double>(fft_size - i) * sample_rate / static_cast<double>(fft_size);
        if (std::abs(frequency_hz) > cutoff_hz) {
            spectrum[i] = std::complex<double>{0.0, 0.0};
        }
    }

    fft(spectrum, true);
    spectrum.resize(n);
    return spectrum;
}

}  // namespace

Signal normalize_signal(const Signal& x) {
    if (x.empty()) {
        throw std::invalid_argument("normalize_signal expects a non-empty signal.");
    }

    const auto max_it = std::max_element(
        x.begin(),
        x.end(),
        [](double a, double b) { return std::abs(a) < std::abs(b); });
    const double scale = std::abs(*max_it);

    Signal y = x;
    if (scale == 0.0) {
        return y;
    }

    for (double& value : y) {
        value /= scale;
    }
    return y;
}

ComplexSignal demodulate_to_complex_baseband(const Signal& real_signal,
                                             double sample_rate,
                                             double carrier_frequency,
                                             double lowpass_cutoff_hz) {
    if (real_signal.empty()) {
        throw std::invalid_argument("demodulate_to_complex_baseband expects a non-empty signal.");
    }
    if (!(sample_rate > 0.0) || !(carrier_frequency > 0.0) || !(lowpass_cutoff_hz > 0.0)) {
        throw std::invalid_argument("sample_rate, carrier_frequency, and lowpass_cutoff_hz must be positive.");
    }
    if (lowpass_cutoff_hz >= 0.5 * sample_rate) {
        throw std::invalid_argument("The low-pass cutoff must stay below Nyquist.");
    }

    ComplexSignal mixed(real_signal.size());
    for (std::size_t i = 0; i < real_signal.size(); ++i) {
        const double time = static_cast<double>(i) / sample_rate;
        mixed[i] = real_signal[i] * std::exp(std::complex<double>{0.0, -2.0 * kPi * carrier_frequency * time});
    }

    ComplexSignal filtered = lowpass_fft(mixed, sample_rate, lowpass_cutoff_hz);
    for (auto& sample : filtered) {
        sample *= 2.0;
    }
    return filtered;
}

}  // namespace ivvq_sonar
