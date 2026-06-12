function src_path = setup_ivvq_sonar(root_dir)
%SETUP_IVVQ_SONAR Add only the Matlab source package to the path.
%
%   SRC_PATH = SETUP_IVVQ_SONAR() adds code/matlab/src to the current
%   Matlab session. Tests and examples stay out of the runtime path.
%
%   SRC_PATH = SETUP_IVVQ_SONAR(ROOT_DIR) uses ROOT_DIR as the Matlab
%   package root instead of the folder that contains this file.

if nargin < 1 || isempty(root_dir)
    root_dir = fileparts(mfilename('fullpath'));
else
    root_dir = char(root_dir);
end

src_path = fullfile(root_dir, 'src');
if ~isfolder(src_path)
    error('ivvq_sonar:Setup:MissingSourceFolder', ...
        'Expected Matlab source folder at "%s".', src_path);
end

addpath(src_path);
rehash;

if nargout == 0
    clear src_path;
end
end
