function wbs2_04_real_to_iq_baseband_range_compression()
%WBS2.4b - Real passband to IQ/baseband range compression.
%
% Aim:
%   Show the full receiver-side chain starting from a real transmitted
%   pulse, converting both the transmit reference and the received echo to
%   complex baseband, and then applying matched filtering and range
%   estimation.
%
% Steps:
%   1. generate a real passband LFM chirp;
%   2. simulate a multi-target real echo with deterministic noise;
%   3. demodulate the transmit pulse and the received echo to IQ/baseband;
%   4. match-filter the complex baseband echo against the complex baseband
%      transmit reference;
%   5. identify the strongest compressed peak and estimate its range.
%
% Analysis:
%   - the complex baseband chirp should closely match the analytical
%     complex baseband reference after demodulation;
%   - the strongest compressed peak should stay on the closest and most
%     reflective target;
%   - the peak phase should stay close to the expected residual carrier
%     phase after demodulation.

root = fileparts(fileparts(mfilename('fullpath')));
src_path = fullfile(root, 'src');
addpath(src_path);
cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>
show_figure = usejava('desktop');

params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
real_chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
complex_reference = ivvq_sonar.generate_lfm_chirp(params, 'Window', 'hann', 'Baseband', true);

sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
targets = [ ...
    struct('position', struct('x', 0.0, 'y', 0.0, 'z', 20.0), 'reflectivity', 1.0, 'label', '20 m target'); ...
    struct('position', struct('x', 0.0, 'y', 0.0, 'z', 34.0), 'reflectivity', 0.8, 'label', '34 m target'); ...
    struct('position', struct('x', 0.0, 'y', 20.0, 'z', 30.0), 'reflectivity', 1.4, 'label', '36 m off-axis') ...
];

noise_std = 2.0e-3;
real_echo = ivvq_sonar.simulate_free_field_echoes( ...
    real_chirp, sonar, targets, ...
    'SpreadingModel', 'inverse_square', ...
    'NoiseStd', noise_std, ...
    'Rng', 2026);

lowpass_cutoff_hz = 0.65 * params.bandwidth;
tx_baseband = ivvq_sonar.demodulate_to_complex_baseband( ...
    real_chirp.samples, ...
    params.sample_rate, ...
    params.carrier_frequency, ...
    lowpass_cutoff_hz);
rx_baseband = ivvq_sonar.demodulate_to_complex_baseband( ...
    real_echo.samples, ...
    params.sample_rate, ...
    params.carrier_frequency, ...
    lowpass_cutoff_hz);

transmit_reference = complex_reference;
transmit_reference.samples = tx_baseband;
transmit_reference.baseband = true;
transmit_reference.kind = 'complex_baseband';

compressed = ivvq_sonar.range_compress(rx_baseband, transmit_reference);
[peak_magnitude, peak_index] = max(compressed.magnitude);
peak_range = compressed.range_axis(peak_index);
peak_delay = compressed.delay(peak_index);
demodulation_error = max(abs(tx_baseband - complex_reference.samples));

expected_phase = -2.0 * pi * params.carrier_frequency * peak_delay;
measured_phase = angle(compressed.samples(peak_index));
phase_error = wrap_to_pi_local(measured_phase - expected_phase);

fprintf('WBS2.4b - Real passband to IQ/baseband range compression\n');
fprintf('sampled effective range: %.3f m\n', peak_range);
fprintf('estimated range: %.3f m\n', peak_range);
fprintf('demodulation max error: %.3e\n', demodulation_error);
fprintf('peak magnitude: %.6f\n', peak_magnitude);
fprintf('peak phase error: %+0.3f rad\n', phase_error);
fprintf('\n');
fprintf('target            true range [m]    expected delay [ms]\n');
fprintf('------------------------------------------------------\n');
for index = 1:numel(targets)
    label = targets(index).label;
    fprintf('%-16s %14.3f %20.3f\n', label, real_echo.ranges(index), real_echo.delays(index) * 1e3);
end

figure('Name', 'WBS2.4b - Real Passband to IQ/Baseband Range Compression', ...
    'Color', 'w', 'Visible', onOffValue(show_figure));

subplot(5, 1, 1);
plot(real_chirp.time * 1e3, real_chirp.samples);
grid on;
title('Real transmitted passband chirp');
xlabel('time [ms]');
ylabel('amplitude');

subplot(5, 1, 2);
plot(real_echo.time * 1e3, real_echo.samples);
grid on;
title('Noisy real received echo before demodulation');
xlabel('time [ms]');
ylabel('amplitude');

subplot(5, 1, 3);
plot(real_chirp.time * 1e3, real(tx_baseband), 'b-', ...
    real_chirp.time * 1e3, imag(tx_baseband), 'r--');
grid on;
title('Demodulated transmit reference');
xlabel('time [ms]');
ylabel('amplitude');
legend('I', 'Q', 'Location', 'best');

subplot(5, 1, 4);
plot(compressed.range_axis, compressed.magnitude);
grid on;
title('Range-compressed profile');
xlabel('slant range [m]');
ylabel('normalized magnitude');

subplot(5, 1, 5);
plot(compressed.range_axis, compressed.magnitude);
grid on;
title('Zoom: compressed peaks at target ranges');
xlabel('slant range [m]');
ylabel('normalized magnitude');
if ~isempty(targets)
    xlim([max(0.0, min(real_echo.ranges) - 5.0), max(real_echo.ranges) + 5.0]);
end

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

function wrapped = wrap_to_pi_local(angle_value)
wrapped = atan2(sin(angle_value), cos(angle_value));
end
