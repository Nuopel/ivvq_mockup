classdef TestLfmChirpGeneration < matlab.unittest.TestCase
    methods (Test)
        function testChirpLengthAndKind(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
            chirp = ivvq_sonar.generate_lfm_chirp(params, 'Window', 'rectangular', 'Baseband', true);

            testCase.verifyEqual(numel(chirp.samples), params.n_samples);
            testCase.verifyEqual(chirp.kind, 'complex_baseband');
        end

        function testRealPassbandIsReal(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 200000.0, 30000.0, 20000.0, 0.02);
            chirp = ivvq_sonar.generate_real_lfm_chirp(params, 'Window', 'hann');

            testCase.verifyEqual(numel(chirp.samples), params.n_samples);
            testCase.verifyTrue(isreal(chirp.samples));
            testCase.verifyEqual(chirp.kind, 'real_passband');
        end

        function testWindowValues(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            rectangular = ivvq_sonar.window_values('rectangular', 4);
            hann_window = ivvq_sonar.window_values('hann', 4);

            testCase.verifyEqual(rectangular, ones(4, 1));
            testCase.verifyEqual(hann_window(1), 0.0, 'AbsTol', 1e-12);
            testCase.verifyEqual(hann_window(end), 0.0, 'AbsTol', 1e-12);
        end
    end
end
