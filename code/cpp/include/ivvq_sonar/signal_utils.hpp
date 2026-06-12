#pragma once

#include <complex>
#include <vector>

namespace ivvq_sonar {

using Signal = std::vector<double>;
using ComplexSignal = std::vector<std::complex<double>>;

Signal normalize_signal(const Signal& x);
ComplexSignal demodulate_to_complex_baseband(const Signal& real_signal,
                                             double sample_rate,
                                             double carrier_frequency,
                                             double lowpass_cutoff_hz);

}  // namespace ivvq_sonar
