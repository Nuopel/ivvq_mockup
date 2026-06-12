function output_file = package_ivvq_sonar_toolbox(output_file)
%PACKAGE_IVVQ_SONAR_TOOLBOX Package the Matlab source tree into an MLTBX.
%
%   PACKAGE_IVVQ_SONAR_TOOLBOX() writes dist/ivvq_sonar.mltbx next to this
%   file.
%
%   PACKAGE_IVVQ_SONAR_TOOLBOX(OUTPUT_FILE) writes the toolbox to the
%   requested location.

root_dir = fileparts(mfilename('fullpath'));
src_dir = fullfile(root_dir, 'src');
original_dir = pwd;
cleanup = onCleanup(@() cd(original_dir));
cd(root_dir);

if nargin < 1 || isempty(output_file)
    output_dir = fullfile(root_dir, 'dist');
    if ~exist(output_dir, 'dir')
        mkdir(output_dir);
    end
    output_file = fullfile(output_dir, 'ivvq_sonar.mltbx');
else
    output_file = char(output_file);
    output_dir = fileparts(output_file);
    if ~isempty(output_dir) && ~exist(output_dir, 'dir')
        mkdir(output_dir);
    end
end

if ~isfolder(src_dir)
    error('ivvq_sonar:Packaging:MissingSourceFolder', ...
        'Expected Matlab source folder at "%s".', src_dir);
end

toolbox_files = local_collect_toolbox_files(root_dir, src_dir);
toolbox_files = [
    toolbox_files
    "src/ivvq_sonar_root.m"
    "README.md"
    "setup_ivvq_sonar.m"
];

opts = matlab.addons.toolbox.ToolboxOptions( ...
    root_dir, ...
    'org-nuopel-ivvq-sonar', ...
    'ToolboxName', 'IVVQ Sonar Matlab', ...
    'ToolboxVersion', '0.1.0', ...
    'Summary', 'Minimal Matlab sonar reference package for the IVVQ WBS.', ...
    'Description', 'Minimal Matlab sonar reference package for the IVVQ WBS.', ...
    'AuthorName', 'Nuopel', ...
    'ToolboxFiles', cellstr(toolbox_files), ...
    'ToolboxMatlabPath', {'src'}, ...
    'OutputFile', output_file);

matlab.addons.toolbox.packageToolbox(opts);
end

function files = local_collect_toolbox_files(root_dir, current_dir)
files = strings(0, 1);
entries = dir(current_dir);
entries = entries(~ismember({entries.name}, {'.', '..'}));

for k = 1:numel(entries)
    entry = entries(k);
    full_name = fullfile(entry.folder, entry.name);
    if entry.isdir
        files = [files; local_collect_toolbox_files(root_dir, full_name)]; %#ok<AGROW>
    elseif any(endsWith(entry.name, {'.m', '.md'}))
        files(end + 1, 1) = replace(string(full_name), string(root_dir) + filesep, ""); %#ok<AGROW>
    end
end
end
