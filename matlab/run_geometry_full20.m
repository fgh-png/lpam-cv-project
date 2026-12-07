function run_geometry_full20()
root=fileparts(fileparts(mfilename('fullpath')));
f=jsondecode(fileread(fullfile(root,'configs','geometry_selection_full20_frozen_v1.json')));
keys={'matlab/geometry_selection_lpam.m','matlab/geometry_map_diagnostics.m','configs/geometry_selection_v1.json','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m'};
hashes=struct2cell(f.code_sha256);
for k=1:numel(keys),assert(strcmp(sha256_file(fullfile(root,keys{k})),hashes{k}),'Full20 frozen code changed');end
run_geometry_selection_study(f.ids(:)',f.weights(:)','geometry_selection_full20_v1');
end
