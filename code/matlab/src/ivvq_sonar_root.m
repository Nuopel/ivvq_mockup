function root_dir = ivvq_sonar_root()
%IVVQ_SONAR_ROOT Return the Matlab package root directory.
%
% This helper lives directly under src/ so toolbox packaging can attach
% src/ to the MATLAB path while still packaging a file from that folder.

root_dir = fileparts(fileparts(mfilename('fullpath')));
end
