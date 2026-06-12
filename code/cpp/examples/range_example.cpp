#include <iostream>
#include <algorithm>
#include <vector>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/processing.hpp"
#include "ivvq_sonar/signal_utils.hpp"

int main() {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto real_chirp = ivvq_sonar::generate_real_lfm_chirp(params, ivvq_sonar::WindowName::Hann);
    const auto baseband_reference = ivvq_sonar::generate_lfm_chirp(params, ivvq_sonar::WindowName::Hann, true);
    const auto tx_baseband = ivvq_sonar::demodulate_to_complex_baseband(
        real_chirp.samples,
        params.sample_rate(),
        params.carrier_frequency(),
        0.65 * params.bandwidth());
    ivvq_sonar::ComplexLfmChirp baseband_chirp = baseband_reference;
    baseband_chirp.samples = tx_baseband;
    baseband_chirp.baseband = true;
    baseband_chirp.kind = "complex_baseband";

    const ivvq_sonar::Position sonar{0.0, 0.0, 0.0};
    const std::vector<ivvq_sonar::PointTarget> targets{
        {ivvq_sonar::Position{0.0, 0.0, 20.0}, 1.0},
    };

    const auto echo = ivvq_sonar::simulate_free_field_echoes(baseband_chirp, sonar, targets, ivvq_sonar::SpreadingModel::None, 0.0);
    const auto compression = ivvq_sonar::range_compress(echo, baseband_chirp, ivvq_sonar::CorrelationBackend::Fft);
    const auto detection = ivvq_sonar::detect_strongest_peak(compression, 0.5);
    double demodulation_error = 0.0;
    for (std::size_t i = 16U; i + 16U < tx_baseband.size(); ++i) {
        demodulation_error = std::max(demodulation_error, std::abs(tx_baseband[i] - baseband_reference.samples[i]));
    }

    std::cout << "WBS4.6 - Real passband to IQ/baseband range estimate\n";
    std::cout << "real chirp kind:   " << real_chirp.kind << '\n';
    std::cout << "baseband kind:     " << baseband_chirp.kind << '\n';
    std::cout << "demod error:       " << demodulation_error << '\n';
    std::cout << "echo kind:         " << echo.kind << '\n';
    std::cout << "compression kind: " << compression.kind << '\n';
    std::cout << "detection kind:    " << detection.kind << '\n';
    std::cout << "peak index:        " << detection.peak_index << '\n';
    std::cout << "peak delay:        " << detection.peak_delay << " s\n";
    std::cout << "peak range:        " << detection.peak_range << " m\n";
    std::cout << "peak magnitude:    " << detection.peak_magnitude << '\n';
    std::cout << "detected:          " << (detection.detected ? "yes" : "no") << '\n';
    return 0;
}
