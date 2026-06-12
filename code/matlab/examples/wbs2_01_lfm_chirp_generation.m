function wbs2_01_lfm_chirp_generation()
%WBS2.2 - LFM chirp generation.
%
% Aim:
%   Build the transmit waveform used by the reference sonar chain.
%
% Steps:
%   1. define the sound-speed, carrier, bandwidth, sample rate, and pulse
%      duration;
%   2. generate the same chirp as a real passband waveform and as a
%      complex baseband waveform;
%   3. compare the rectangular and Hann windows;
%   4. inspect the spectrum to confirm the requested bandwidth and
%      windowing effect.
%
% Analysis:
%   - the signal length must match the configured pulse duration;
%   - the real waveform should stay within the carrier band;
%   - the complex waveform is the processing-friendly reference used by
%     later echo and range-compression blocks;
%   - the Hann window reduces edge discontinuities and lowers sidelobes.

root = fileparts(fileparts(mfilename('fullpath')));
src_path = fullfile(root, 'src');
addpath(src_path);
cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>
show_figure = usejava('desktop');

params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
real_rectangular = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'rectangular');
real_hann = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
complex_baseband = ivvq_sonar.generate_lfm_chirp(params, 'Window', 'rectangular', 'Baseband', true);
rectangular_window = ivvq_sonar.window_values('rectangular', params.n_samples);
hann_window = ivvq_sonar.window_values('hann', params.n_samples);

fprintf('WBS2.2 - LFM chirp generation\n');
fprintf('sample rate:       %.1f Hz\n', params.sample_rate);
fprintf('carrier frequency: %.1f Hz\n', params.carrier_frequency);
fprintf('bandwidth:         %.1f Hz\n', params.bandwidth);
fprintf('duration:          %.4f s\n', params.duration);
fprintf('samples:           %d\n', params.n_samples);
fprintf('wavelength:        %.4f m\n', params.wavelength);
fprintf('range resolution:  %.4f m\n', params.range_resolution);
fprintf('processing gain:   %.2f dB\n', params.processing_gain_db);
fprintf('\n');
fprintf('real passband start frequency: %.1f Hz\n', params.carrier_frequency - 0.5 * params.bandwidth);
fprintf('real passband end frequency:   %.1f Hz\n', params.carrier_frequency + 0.5 * params.bandwidth);
fprintf('baseband start frequency:      %.1f Hz\n', -0.5 * params.bandwidth);
fprintf('baseband end frequency:        %.1f Hz\n', 0.5 * params.bandwidth);
fprintf('\n');
fprintf('rectangular edge amplitude: %.3f\n', abs(real_rectangular.samples(1)));
fprintf('hann edge amplitude:        %.3f\n', abs(real_hann.samples(1)));
fprintf('hann peak amplitude:        %.3f\n', max(abs(real_hann.samples)));

figure('Name', 'WBS2.2 - LFM Chirp Generation', 'Color', 'w', 'Visible', onOffValue(show_figure));

subplot(4, 1, 1);
plot(real_rectangular.time * 1e3, real_rectangular.samples);
grid on;
title('Real passband waveform emitted by the transducer');
ylabel('pressure-like amplitude');

subplot(4, 1, 2);
plot(complex_baseband.time * 1e3, real(complex_baseband.samples), 'DisplayName', 'I = real');
hold on;
plot(complex_baseband.time * 1e3, imag(complex_baseband.samples), 'DisplayName', 'Q = imag');
grid on;
title('Complex baseband representation used for processing');
ylabel('amplitude');
legend('Location', 'northeast');

subplot(4, 1, 3);
plot(real_rectangular.time * 1e3, rectangular_window, 'DisplayName', 'rectangular');
hold on;
plot(real_hann.time * 1e3, hann_window, 'DisplayName', 'Hann');
grid on;
title('Transmit pulse window');
ylabel('amplitude');
legend('Location', 'northeast');

subplot(4, 1, 4);
n = numel(real_rectangular.samples);
if mod(n, 2) == 0
    k = -n/2:n/2-1;
else
    k = -(n-1)/2:(n-1)/2;
end
frequency_axis = fftshift(k * (params.sample_rate / n));
rectangular_spectrum = fftshift(fft(real_rectangular.samples));
hann_spectrum = fftshift(fft(real_hann.samples));
rectangular_spectrum_db = 20.0 * log10(max(abs(rectangular_spectrum), 1e-12) / max(abs(rectangular_spectrum)));
hann_spectrum_db = 20.0 * log10(max(abs(hann_spectrum), 1e-12) / max(abs(hann_spectrum)));
plot(frequency_axis / 1e3, rectangular_spectrum_db, 'DisplayName', 'rectangular');
hold on;
plot(frequency_axis / 1e3, hann_spectrum_db, 'DisplayName', 'Hann');
grid on;
title('Windowed chirp spectra');
xlabel('frequency [kHz]');
ylabel('level [dB]');
ylim([-80 5]);
legend('Location', 'northeast');

if ~show_figure
    close(gcf);
end

end

function value = onOffValue(flag)
if flag
    value = 'on';
else
    value = 'off';
end
end
