function fingerprint_environment()
% Resolve active functions after a clean MATLAB path and pinned dependencies.
old=path;cleanup=onCleanup(@()path(old));root=fileparts(fileparts(mfilename('fullpath')));
restoredefaultpath;addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
run(fullfile(root,'third_party','vlfeat-0.9.21','toolbox','vl_setup.m'));
names={'vl_sift','vl_ubcmatch','ransac','normalise2dpts','homographyAlign', ...
    'calcHomo','imwarp','projective2d','ssim','psnr','interp2', ...
    'seamBlending','seamImproving','mexDenseSIFT','mexDiscreteFlow','graphCutMex'};
resolved=struct;for k=1:numel(names),resolved.(names{k})=which(names{k},'-all');end
s=struct('version',version,'products',ver,'vlfeat',vl_version, ...
    'architecture',computer,'blas',version('-blas'),'lapack',version('-lapack'), ...
    'resolved',resolved,'historical_rng','rng(0), MATLAB default generator', ...
    'ransac_confidence',99,'effective_max_trials',2000,'distance_threshold',.01);
out=fullfile(root,'results','environment_forensic');if ~isfolder(out),mkdir(out);end
fid=fopen(fullfile(out,'fingerprint.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(s,PrettyPrint=true));fclose(fid);
disp('FORENSIC ENVIRONMENT SNAPSHOT COMPLETE');
end
