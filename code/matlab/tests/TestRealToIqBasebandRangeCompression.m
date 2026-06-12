classdef TestRealToIqBasebandRangeCompression < matlab.unittest.TestCase
    methods (Test)
        function testDemodulationMatchesComplexReference(testCase)
            src_path = fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src');
            addpath(src_path);
            cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
            real_chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
            complex_reference = ivvq_sonar.generate_lfm_chirp(params, 'Window', 'hann', 'Baseband', true);

            demodulated = ivvq_sonar.demodulate_to_complex_baseband( ...
                real_chirp.samples, ...
                params.sample_rate, ...
                params.carrier_frequency, ...
                0.65 * params.bandwidth);

            interior = 17:(numel(complex_reference.samples) - 16);
            testCase.verifyLessThan(max(abs(demodulated(interior) - complex_reference.samples(interior))), 1e-3);
            testCase.verifyEqual(size(demodulated), size(real_chirp.samples));
            testCase.verifyTrue(~isreal(demodulated));
        end

        function testRealToIqRangeCompressionMatchesExpectedPeak(testCase)
            src_path = fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src');
            addpath(src_path);
            cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
            real_chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
            complex_reference = ivvq_sonar.generate_lfm_chirp(params, 'Window', 'hann', 'Baseband', true);
            sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
            targets = [ ...
                struct('position', struct('x', 0.0, 'y', 0.0, 'z', 20.0), 'reflectivity', 1.0, 'label', '20 m target'); ...
                struct('position', struct('x', 0.0, 'y', 0.0, 'z', 34.0), 'reflectivity', 0.8, 'label', '34 m target'); ...
                struct('position', struct('x', 0.0, 'y', 20.0, 'z', 30.0), 'reflectivity', 1.4, 'label', '36 m off-axis') ...
            ];

            real_echo = ivvq_sonar.simulate_free_field_echoes( ...
                real_chirp, sonar, targets, ...
                'SpreadingModel', 'inverse_square', ...
                'NoiseStd', 2.0e-3, ...
                'Rng', 2026);

            tx_baseband = ivvq_sonar.demodulate_to_complex_baseband( ...
                real_chirp.samples, ...
                params.sample_rate, ...
                params.carrier_frequency, ...
                0.65 * params.bandwidth);
            rx_baseband = ivvq_sonar.demodulate_to_complex_baseband( ...
                real_echo.samples, ...
                params.sample_rate, ...
                params.carrier_frequency, ...
                0.65 * params.bandwidth);

            transmit_reference = complex_reference;
            transmit_reference.samples = tx_baseband;
            transmit_reference.baseband = true;
            transmit_reference.kind = 'complex_baseband';

            compressed = ivvq_sonar.range_compress(rx_baseband, transmit_reference);
            [~, peak_index] = max(compressed.magnitude);

            testCase.verifyEqual(compressed.range_axis(peak_index), 20.0, ...
                'AbsTol', params.sound_speed / params.sample_rate);

            expected_phase = -2.0 * pi * params.carrier_frequency * compressed.delay(peak_index);
            phase_error = wrapToPiLocal(angle(compressed.samples(peak_index)) - expected_phase);
            testCase.verifyLessThan(abs(phase_error), 5.0e-2);
        end
    end
end

function wrapped = wrapToPiLocal(angle_value)
wrapped = atan2(sin(angle_value), cos(angle_value));
end
