classdef TestRangeCompression < matlab.unittest.TestCase
    methods (Test)
        function testMatchedFilterRejectsInvalidInputs(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            testCase.verifyError(@() ivvq_sonar.matched_filter(zeros(2, 2), ones(4, 1)), 'ivvq_sonar:matched_filter:NonVectorInput');
            testCase.verifyError(@() ivvq_sonar.matched_filter([], ones(4, 1)), 'ivvq_sonar:matched_filter:NonVectorInput');
        end

        function testRangeCompressionSingleTargetPeakMatchesTrueRange(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
            chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
            sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
            target = struct('position', struct('x', 0.0, 'y', 0.0, 'z', 20.0), 'reflectivity', 1.0, 'label', 'target');

            echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, target, 'SpreadingModel', 'none');
            compressed = ivvq_sonar.range_compress(echo.samples, chirp);
            [~, peak_index] = max(compressed.magnitude);

            testCase.verifyEqual(compressed.range_axis(peak_index), 20.0, 'AbsTol', chirp.parameters.sound_speed / chirp.parameters.sample_rate);
            testCase.verifyEqual(compressed.magnitude(peak_index), 1.0, 'AbsTol', 1e-9);
        end

        function testRangeCompressionPreservesAbsoluteScale(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.004);
            chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');
            sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
            target = struct('position', struct('x', 0.0, 'y', 0.0, 'z', 20.0), 'reflectivity', 1.0, 'label', 'target');

            echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, target, 'SpreadingModel', 'none');
            compressed = ivvq_sonar.range_compress(echo.samples, chirp, 'Normalize', false);

            testCase.verifyGreaterThan(max(compressed.magnitude), 1.0);
        end
    end
end
