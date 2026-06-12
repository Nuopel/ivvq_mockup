#include <iostream>

#include "ivvq_sonar/chirp.hpp"

int main() {
    const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
    const auto real_rectangular = ivvq_sonar::generate_real_lfm_chirp(params, ivvq_sonar::WindowName::Rectangular);
    const auto real_hann = ivvq_sonar::generate_real_lfm_chirp(params, ivvq_sonar::WindowName::Hann);
    const auto complex_baseband = ivvq_sonar::generate_lfm_chirp(params);

    std::cout << "WBS4.4 - Chirp generation\n";
    std::cout << "sample rate:       " << params.sample_rate() << " Hz\n";
    std::cout << "carrier frequency: " << params.carrier_frequency() << " Hz\n";
    std::cout << "bandwidth:         " << params.bandwidth() << " Hz\n";
    std::cout << "duration:          " << params.duration() << " s\n";
    std::cout << "samples:           " << params.n_samples() << '\n';
    std::cout << "wavelength:        " << params.wavelength() << " m\n";
    std::cout << "range resolution:  " << params.range_resolution() << " m\n";
    std::cout << "processing gain:   " << params.processing_gain_db() << " dB\n";
    std::cout << "rectangular edge amplitude: " << real_rectangular.samples.front() << '\n';
    std::cout << "hann edge amplitude:        " << real_hann.samples.front() << '\n';
    std::cout << "baseband kind:              " << complex_baseband.kind << '\n';

    return 0;
}
