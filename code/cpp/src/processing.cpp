#include "ivvq_sonar/processing.hpp"

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstddef>
#include <limits>
#include <stdexcept>
#include <vector>

namespace ivvq_sonar {

namespace {

std::vector<double> make_delay_axis(std::size_t n_samples, double sample_rate) {
    std::vector<double> axis(n_samples, 0.0);
    for (std::size_t i = 0; i < n_samples; ++i) {
        axis[i] = static_cast<double>(i) / sample_rate;
    }
    return axis;
}

std::vector<double> make_range_axis(const std::vector<double>& delay_axis, double sound_speed) {
    std::vector<double> axis(delay_axis.size(), 0.0);
    for (std::size_t i = 0; i < delay_axis.size(); ++i) {
        axis[i] = 0.5 * sound_speed * delay_axis[i];
    }
    return axis;
}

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
        const double angle = 2.0 * std::acos(-1.0) / static_cast<double>(len) * (invert ? -1.0 : 1.0);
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

std::vector<std::complex<double>> convolve_fft(const std::vector<std::complex<double>>& a,
                                               const std::vector<std::complex<double>>& b) {
    const std::size_t output_size = a.size() + b.size() - 1U;
    const std::size_t fft_size = next_power_of_two(output_size);
    std::vector<std::complex<double>> fa(fft_size, std::complex<double>{0.0, 0.0});
    std::vector<std::complex<double>> fb(fft_size, std::complex<double>{0.0, 0.0});
    std::copy(a.begin(), a.end(), fa.begin());
    std::copy(b.begin(), b.end(), fb.begin());
    fft(fa, false);
    fft(fb, false);
    for (std::size_t i = 0; i < fft_size; ++i) {
        fa[i] *= fb[i];
    }
    fft(fa, true);
    fa.resize(output_size);
    return fa;
}

std::vector<std::complex<double>> correlation_direct(const std::vector<std::complex<double>>& echo,
                                                     const std::vector<std::complex<double>>& chirp) {
    const std::size_t n_samples = echo.size() - chirp.size() + 1U;
    std::vector<std::complex<double>> samples(n_samples, std::complex<double>{0.0, 0.0});
    for (std::size_t delay_index = 0; delay_index < n_samples; ++delay_index) {
        std::complex<double> accumulator{0.0, 0.0};
        for (std::size_t i = 0; i < chirp.size(); ++i) {
            accumulator += echo[i + delay_index] * std::conj(chirp[i]);
        }
        samples[delay_index] = accumulator;
    }
    return samples;
}

std::vector<std::complex<double>> correlation_optimized(const std::vector<std::complex<double>>& echo,
                                                        const std::vector<std::complex<double>>& chirp) {
    const std::size_t n_samples = echo.size() - chirp.size() + 1U;
    std::vector<std::complex<double>> chirp_conj(chirp.size());
    for (std::size_t i = 0; i < chirp.size(); ++i) {
        chirp_conj[i] = std::conj(chirp[i]);
    }

    std::vector<std::complex<double>> samples(n_samples, std::complex<double>{0.0, 0.0});
    for (std::size_t delay_index = 0; delay_index < n_samples; ++delay_index) {
        std::complex<double> accumulator{0.0, 0.0};
        const std::complex<double>* echo_ptr = echo.data() + delay_index;
        for (std::size_t i = 0; i < chirp.size(); ++i) {
            accumulator += echo_ptr[i] * chirp_conj[i];
        }
        samples[delay_index] = accumulator;
    }
    return samples;
}

std::vector<std::complex<double>> correlation_fft(const std::vector<std::complex<double>>& echo,
                                                  const std::vector<std::complex<double>>& chirp) {
    std::vector<std::complex<double>> reversed_conj(chirp.size());
    for (std::size_t i = 0; i < chirp.size(); ++i) {
        reversed_conj[i] = std::conj(chirp[chirp.size() - 1U - i]);
    }

    const std::vector<std::complex<double>> convolution = convolve_fft(echo, reversed_conj);
    const std::size_t n_samples = echo.size() - chirp.size() + 1U;
    std::vector<std::complex<double>> samples(n_samples, std::complex<double>{0.0, 0.0});
    const std::size_t offset = chirp.size() - 1U;
    for (std::size_t i = 0; i < n_samples; ++i) {
        samples[i] = convolution[offset + i];
    }
    return samples;
}

std::size_t strongest_peak_index(const std::vector<std::complex<double>>& samples) {
    if (samples.empty()) {
        throw std::invalid_argument("range compression samples must not be empty.");
    }

    std::size_t peak_index = 0U;
    double peak_magnitude = std::abs(samples[0]);
    for (std::size_t i = 1; i < samples.size(); ++i) {
        const double magnitude = std::abs(samples[i]);
        if (magnitude > peak_magnitude) {
            peak_magnitude = magnitude;
            peak_index = i;
        }
    }
    return peak_index;
}

}  // namespace

RangeCompression matched_filter(const FreeFieldEcho& echo,
                                const ComplexLfmChirp& chirp,
                                CorrelationBackend backend) {
    if (echo.samples.empty()) {
        throw std::invalid_argument("echo.samples must not be empty.");
    }
    if (chirp.samples.empty()) {
        throw std::invalid_argument("chirp.samples must not be empty.");
    }
    if (echo.samples.size() < chirp.samples.size()) {
        throw std::invalid_argument("echo must be at least as long as the chirp in this reference implementation.");
    }

    const std::size_t n_samples = echo.samples.size() - chirp.samples.size() + 1U;
    const double sample_rate = chirp.parameters.sample_rate();
    const double sound_speed = chirp.parameters.sound_speed();

    std::vector<std::complex<double>> samples;
    std::string kind;
    switch (backend) {
    case CorrelationBackend::Direct:
        samples = correlation_direct(echo.samples, chirp.samples);
        kind = "range_compression_direct";
        break;
    case CorrelationBackend::Optimized:
        samples = correlation_optimized(echo.samples, chirp.samples);
        kind = "range_compression_optimized";
        break;
    case CorrelationBackend::Fft:
        samples = correlation_fft(echo.samples, chirp.samples);
        kind = "range_compression_fft";
        break;
    }

    const std::vector<double> delay_axis = make_delay_axis(n_samples, sample_rate);
    const std::vector<double> range_axis = make_range_axis(delay_axis, sound_speed);
    const std::size_t peak_index = strongest_peak_index(samples);
    const double peak_magnitude = std::abs(samples[peak_index]);

    return RangeCompression{
        delay_axis,
        range_axis,
        std::move(samples),
        peak_index,
        delay_axis[peak_index],
        range_axis[peak_index],
        peak_magnitude,
        kind,
    };
}

RangeCompression range_compress(const FreeFieldEcho& echo,
                                const ComplexLfmChirp& chirp,
                                CorrelationBackend backend) {
    return matched_filter(echo, chirp, backend);
}

RangeDetection detect_strongest_peak(const RangeCompression& compression, double threshold) {
    if (compression.samples.empty()) {
        throw std::invalid_argument("compression.samples must not be empty.");
    }
    if (threshold < 0.0) {
        throw std::invalid_argument("threshold must be non-negative.");
    }

    const bool detected = compression.peak_magnitude >= threshold;
    return RangeDetection{
        detected,
        compression.peak_index,
        compression.peak_delay,
        compression.peak_range,
        compression.peak_magnitude,
        threshold,
        "range_detection",
    };
}

}  // namespace ivvq_sonar
