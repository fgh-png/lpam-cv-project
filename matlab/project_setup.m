function [root,policy]=project_setup()
% Public entry-point initialization; all dependencies are project-local.
root=fileparts(fileparts(mfilename('fullpath')));
repo=fullfile(root,'third_party','LPAM_seam-cutting-main');
assert(isfolder(repo),'Run scripts/Fetch-Upstream.ps1 first');addpath(genpath(repo));
setup=fullfile(root,'third_party','vlfeat-0.9.21','toolbox','vl_setup.m');
assert(isfile(setup),'Run scripts/Fetch-VLFeat.ps1 first');run(setup);
policy=struct('release',jsondecode(fileread(fullfile(root,'configs','main_method_v1.json'))), ...
    'base',jsondecode(fileread(fullfile(root,'configs','geometry_selection_v1.json'))), ...
    'ablation',jsondecode(fileread(fullfile(root,'configs','geometry_visibility_v2.json'))), ...
    'aggressive',jsondecode(fileread(fullfile(root,'configs','aggressive_expansion_v1.json'))));
assert(policy.release.lambda==policy.ablation.lambda&&policy.release.evaluation_window==21,'Release parameters disagree');
end
