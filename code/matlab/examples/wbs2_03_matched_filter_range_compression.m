function wbs2_03_matched_filter_range_compression()
%WBS2.4 - Matched filtering and range compression.
%
% Aim:
%   Compress the raw echo with the transmit pulse and recover range from
%   the main correlation peak.
%
% Steps:
%   1. reuse the same transmit pulse and target geometry as WBS2.3;
%   2. simulate a clean echo and a noisy echo;
%   3. apply matched filtering / range compression;
%   4. locate the strongest compressed peak and convert it to range;
%   5. plot the raw echo and the compressed profiles.
%
% Analysis:
%   - the compressed peak should fall close to the true target range;
%   - the peak should be much sharper than the raw echo magnitude;
%   - this is the first block where the sonar chain produces a range
%     estimate rather than only a raw waveform.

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

noise_std = 0*3.0e-4;
clean_echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, targets, 'SpreadingModel', 'inverse_square');
noisy_echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, targets, 'SpreadingModel', 'inverse_square', 'NoiseStd', noise_std);

clean_compressed = ivvq_sonar.range_compress(clean_echo.samples, chirp, 'Normalize', false);
noisy_compressed = ivvq_sonar.range_compress(noisy_echo.samples, chirp, 'Normalize', false);
compressed = ivvq_sonar.range_compress(noisy_echo.samples, chirp);

peak_index = find(compressed.magnitude == max(compressed.magnitude), 1, 'first');
peak_range = compressed.range_axis(peak_index);

fprintf('WBS2.4 - Matched filtering and range compression\n');
fprintf('range resolution c/(2 BW): %.4f m\n', params.range_resolution);
fprintf('ideal time-bandwidth gain: %.2f dB\n', params.processing_gain_db);
fprintf('strongest compressed peak: %.3f m\n', peak_range);
fprintf('\n');
fprintf('target            true range [m]    expected delay [ms]\n');
fprintf('------------------------------------------------------\n');
for index = 1:numel(targets)
    label = targets(index).label;
    fprintf('%-16s %14.3f %20.3f\n', label, noisy_echo.ranges(index), noisy_echo.delays(index) * 1e3);
end

figure('Name', 'WBS2.4 - Matched Filtering and Range Compression', 'Color', 'w', 'Visible', onOffValue(show_figure));

subplot(4, 1, 1);
plot(chirp.time * 1e3, chirp.samples);
grid on;
title('Real transmitted LFM chirp');
xlabel('time [ms]');
ylabel('amplitude');

subplot(4, 1, 2);
plot(noisy_echo.time * 1e3, noisy_echo.samples);
grid on;
title('Noisy raw received signal before matched filtering');
xlabel('time [ms]');
ylabel('amplitude');

subplot(4, 1, 3);
plot(compressed.range_axis, compressed.magnitude);
grid on;
title('Range-compressed profile');
xlabel('slant range [m]');
ylabel('normalized magnitude');

subplot(4, 1, 4);
plot(compressed.range_axis, compressed.magnitude);
grid on;
title('Zoom: compressed peaks at target ranges');
xlabel('slant range [m]');
ylabel('normalized magnitude');
if ~isempty(targets)
    xlim([max(0.0, min(noisy_echo.ranges) - 5.0), max(noisy_echo.ranges) + 5.0]);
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
