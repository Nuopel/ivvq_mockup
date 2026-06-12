function iq_signal = demodulate_to_complex_baseband(real_signal, sample_rate, carrier_frequency, lowpass_cutoff_hz)
%DEMODULATE_TO_COMPLEX_BASEBAND Convert a real passband waveform to IQ/baseband.

validateattributes(real_signal, {'numeric'}, {'vector', 'nonempty', 'real', 'finite'});
validateattributes(sample_rate, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(carrier_frequency, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(lowpass_cutoff_hz, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});

if lowpass_cutoff_hz >= 0.5 * sample_rate
    error('ivvq_sonar:demodulate_to_complex_baseband:NyquistViolation', ...
        'The low-pass cutoff must stay below the Nyquist frequency.');
end

signal = real_signal(:);
n_samples = numel(signal);
time = (0:n_samples-1).' ./ sample_rate;
mixed = signal .* exp(-1i * 2.0 * pi * carrier_frequency .* time);
iq_signal = 2.0 .* lowpass_fft(mixed, sample_rate, lowpass_cutoff_hz);
end

function filtered_signal = lowpass_fft(signal, sample_rate, cutoff_hz)
n_samples = numel(signal);
if n_samples == 0
    filtered_signal = signal;
    return;
end

if mod(n_samples, 2) == 0
    frequency_bins = (-n_samples / 2 : n_samples / 2 - 1).';
else
    frequency_bins = (-(n_samples - 1) / 2 : (n_samples - 1) / 2).';
end
frequencies_hz = frequency_bins .* (sample_rate / n_samples);

spectrum = fftshift(fft(signal));
spectrum(abs(frequencies_hz) > cutoff_hz) = 0.0;
filtered_signal = ifft(ifftshift(spectrum));
end
