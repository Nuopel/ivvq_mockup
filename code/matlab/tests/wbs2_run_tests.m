function results = wbs2_run_tests()
%WBS2_RUN_TESTS Run the full WBS2 Matlab unit-test suite.

tests_root = fileparts(mfilename('fullpath'));
src_path = fullfile(fileparts(tests_root), 'src');
addpath(src_path);
cleanup = onCleanup(@() rmpath(src_path)); %#ok<NASGU>

suite = matlab.unittest.TestSuite.fromFile(fullfile(tests_root, 'TestLfmChirpGeneration.m'));
suite = [suite, matlab.unittest.TestSuite.fromFile(fullfile(tests_root, 'TestFreeFieldEchoSimulation.m'))];
suite = [suite, matlab.unittest.TestSuite.fromFile(fullfile(tests_root, 'TestRangeCompression.m'))];
suite = [suite, matlab.unittest.TestSuite.fromFile(fullfile(tests_root, 'TestRealToIqBasebandRangeCompression.m'))];

results = run(suite);
end
