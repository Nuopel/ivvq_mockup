function wbs2_02_free_field_echo_simulation()
%WBS2.3 - Free-field echo simulation.
%
% Aim:
%   Turn the transmit chirp into a minimal received echo scenario.
%
% Steps:
%   1. generate the reference transmit pulse;
%   2. place a few point targets in a monostatic geometry;
%   3. compute round-trip delays and simple amplitude scaling;
%   4. add optional white noise to emulate a raw hydrophone-like signal;
%   5. plot the raw received echo and its magnitude envelope.
%
% Analysis:
%   - the delayed pulses should appear at 2R/c;
%   - the raw echo is still uncompressed, so its magnitude is only an
%     envelope view of the received waveform;
%   - this example is the input to the matched-filter step in WBS2.4.
root = fileparts(fileparts(mfilename('fullpath')));
src_path = fullfile(root, 'src');
addpath(src_path);
cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>
show_figure = usejava('desktop');

params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');

sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
targets = [ ...
    struct('position', struct('x', 0.0, 'y', 0.0, 'z', 20.0), 'reflectivity', 1.0, 'label', '20 m target'); ...
    struct('position', struct('x', 0.0, 'y', 0.0, 'z', 34.0), 'reflectivity', 0.8, 'label', '34 m target'); ...
    struct('position', struct('x', 0.0, 'y', 20.0, 'z', 30.0), 'reflectivity', 1.4, 'label', '36 m off-axis') ...
];

noise_std = 3.0e-4;
rng(2026);
clean_echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, targets, 'SpreadingModel', 'inverse_square');
noisy_echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, targets, 'SpreadingModel', 'inverse_square', 'NoiseStd', noise_std);

fprintf('WBS2.3 - Free-field echo simulation\n');
fprintf('sample rate: %.1f Hz\n', params.sample_rate);
fprintf('chirp duration: %.2f ms\n', params.duration * 1e3);
fprintf('noise std: %.2e\n', noise_std);
fprintf('\n');
fprintf('target            range [m]    delay [ms]    delay [samples]    |amplitude|\n');
fprintf('----------------------------------------------------------------------------\n');
for index = 1:numel(targets)
    label = targets(index).label;
    fprintf('%-16s %9.3f %11.3f %16d %14.6e\n', label, clean_echo.ranges(index), clean_echo.delays(index) * 1e3, clean_echo.delay_samples(index), abs(clean_echo.amplitudes(index)));
end

figure('Name', 'WBS2.3 - Free-Field Echo Simulation', 'Color', 'w', 'Visible', onOffValue(show_figure));

subplot(3, 1, 1);
plot(chirp.time * 1e3, chirp.samples);
grid on;
title('Real transmitted LFM chirp');
ylabel('amplitude');

subplot(3, 1, 2);
plot(noisy_echo.time * 1e3, noisy_echo.samples, 'DisplayName', 'noisy hydrophone-like signal');
hold on;
plot(clean_echo.time * 1e3, clean_echo.samples, 'DisplayName', 'clean echo');
for index = 1:numel(targets)
    xline(clean_echo.delays(index) * 1e3, 'k--', targets(index).label, 'LabelOrientation', 'horizontal');
end
grid on;
title('Received delayed echoes with additive white noise');
xlabel('time [ms]');
ylabel('amplitude');
legend('Location', 'northeast');

subplot(3, 1, 3);
plot(clean_echo.time * 1e3, abs(clean_echo.samples), 'DisplayName', 'clean magnitude');
grid on;
title('Clean echo magnitude');
xlabel('time [ms]');
ylabel('|amplitude|');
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
