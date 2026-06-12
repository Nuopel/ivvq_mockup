classdef TestFreeFieldEchoSimulation < matlab.unittest.TestCase
    methods (Test)
        function testSingleTargetEchoStartsAtExpectedSampleDelay(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 100000.0, 25000.0, 10000.0, 0.001);
            chirp = ivvq_sonar.generate_lfm_chirp(params);
            sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
            target = struct('position', struct('x', 0.0, 'y', 0.0, 'z', 15.0), 'reflectivity', 1.0, 'label', 'target');

            echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, target, 'SpreadingModel', 'none');

            expected_delay_samples = round((2.0 * 15.0 / 1500.0) * chirp.parameters.sample_rate);
            testCase.verifyEqual(echo.delay_samples(1), expected_delay_samples);
            testCase.verifyEqual(find(abs(echo.samples) > 0.0, 1, 'first'), expected_delay_samples + 1);
            testCase.verifyEqual(echo.samples(expected_delay_samples + 1), echo.amplitudes(1) * chirp.samples(1));
        end

        function testInverseSquareSpreadingDecreasesWithRange(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            near = ivvq_sonar.spreading_amplitude(10.0, 'inverse_square');
            far = ivvq_sonar.spreading_amplitude(20.0, 'inverse_square');

            testCase.verifyEqual(far, near / 4.0);
        end

        function testRealPassbandEchoStaysReal(testCase)
            addpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'));
            cleanup = onCleanup(@() rmpath(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'src'))); %#ok<NASGU>

            params = ivvq_sonar.signal_parameters(1500.0, 100000.0, 20000.0, 10000.0, 0.001);
            chirp = ivvq_sonar.generate_real_lfm_chirp(params);
            sonar = struct('x', 0.0, 'y', 0.0, 'z', 0.0);
            target = struct('position', struct('x', 0.0, 'y', 0.0, 'z', 15.0), 'reflectivity', 1.0, 'label', 'target');

            echo = ivvq_sonar.simulate_free_field_echoes(chirp, sonar, target, 'SpreadingModel', 'none');

            testCase.verifyTrue(isreal(echo.samples));
            testCase.verifyTrue(isreal(echo.amplitudes));
        end
    end
end

