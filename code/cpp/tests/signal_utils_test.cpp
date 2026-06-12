#include <algorithm>
#include <cmath>
#include <complex>
#include <stdexcept>

#include "ivvq_sonar/chirp.hpp"
#include "ivvq_sonar/signal_parameters.hpp"
#include "ivvq_sonar/signal_utils.hpp"

namespace {

bool near(double a, double b, double eps = 1e-12) {
    return std::abs(a - b) <= eps;
}

}  // namespace

int main() {
    {
        const ivvq_sonar::Signal x{0.0, 2.0, -4.0, 1.0};
        const ivvq_sonar::Signal y = ivvq_sonar::normalize_signal(x);
        if (y.size() != x.size() || !near(y[0], 0.0) || !near(y[1], 0.5) || !near(y[2], -1.0) || !near(y[3], 0.25)) {
            return 1;
        }
    }

    {
        const ivvq_sonar::Signal x{0.0, 0.0, 0.0};
        const ivvq_sonar::Signal y = ivvq_sonar::normalize_signal(x);
        if (y != x) {
            return 1;
        }
    }

    {
        bool threw = false;
        try {
            const ivvq_sonar::Signal empty{};
            (void)ivvq_sonar::normalize_signal(empty);
        } catch (const std::invalid_argument&) {
            threw = true;
        }
        if (!threw) {
            return 1;
        }
    }

    {
        const ivvq_sonar::SignalParameters params(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
        const auto real_chirp = ivvq_sonar::generate_real_lfm_chirp(params, ivvq_sonar::WindowName::Hann);
        const auto complex_reference = ivvq_sonar::generate_lfm_chirp(params, ivvq_sonar::WindowName::Hann, true);
        const auto demodulated = ivvq_sonar::demodulate_to_complex_baseband(real_chirp.samples,
                                                                             params.sample_rate(),
                                                                             params.carrier_frequency(),
                                                                             0.65 * params.bandwidth());
        if (demodulated.size() != complex_reference.samples.size()) {
            return 1;
        }
        double max_error = 0.0;
        for (std::size_t i = 16U; i + 16U < demodulated.size(); ++i) {
            max_error = std::max(max_error, std::abs(demodulated[i] - complex_reference.samples[i]));
        }
        if (!(max_error < 1e-3)) {
            return 1;
        }
    }

    return 0;
}
