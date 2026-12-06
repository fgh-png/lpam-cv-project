function report = check_environment()
% Probe dependencies with executable smoke checks, without changing upstream.
root = fileparts(fileparts(mfilename('fullpath')));
repo = fullfile(root, 'third_party', 'LPAM_seam-cutting-main');
addpath(repo, fullfile(repo,'modelspecific'), fullfile(repo,'maxflow-v3.03.src'), ...
    fullfile(repo,'SIFTflow'), fullfile(repo,'SIFTflow','mexDenseSIFT'), ...
    fullfile(repo,'SIFTflow','mexDiscreteFlow'));
out = fullfile(root,'results','environment'); if ~isfolder(out), mkdir(out); end
report = struct('timestamp',char(datetime('now','Format','yyyy-MM-dd HH:mm:ss')), ...
    'version',version,'release',version('-release'),'platform',computer, ...
    'mex_extension',mexext,'products',ver);
report.compiler = evalc('disp(mex.getCompilerConfigurations(''C++'',''Selected''))');
required = {'detectSIFTFeatures','extractFeatures','matchFeatures','ransac', ...
    'imwarp','projective2d','ssim','imbinarize','imfill', ...
    'mexDenseSIFT','mexDiscreteFlow','graphCutMex'};
for k=1:numel(required)
    name=required{k}; report.functions.(name)=which(name);
end
rng(0); img=rand(64,64,3);
report.smoke = struct();
try
    pts=detectSIFTFeatures(rgb2gray(img));
    report.smoke.sift=struct('passed',true,'feature_count',pts.Count);
catch err, report.smoke.sift=failed(err); end
try
    [energy,labels]=graphCutMex([10 0;0 10],[1 2 1 1]);
    assert(abs(energy-1)<1e-9 && isequal(labels(:),[0;1]),'Unexpected min-cut output');
    report.smoke.graphcut=struct('passed',true,'energy',energy,'labels',labels);
catch err, report.smoke.graphcut=failed(err); end
try
    descriptors=mexDenseSIFT(img,3,1);
    para=struct('alpha',510,'d',10200,'gamma',1.275,'nlevels',4, ...
        'wsize',2,'topwsize',10,'nTopIterations',2,'nIterations',2);
    [vx,vy]=SIFTflowc2f(descriptors,descriptors,para);
    assert(all(isfinite(vx(:))) && all(isfinite(vy(:))));
    report.smoke.siftflow=struct('passed',true,'descriptor_size',size(descriptors), ...
        'maximum_absolute_flow',max([abs(vx(:));abs(vy(:))]), ...
        'note','Two iterations for dependency smoke check only, not an experiment');
catch err, report.smoke.siftflow=failed(err); end
fid=fopen(fullfile(out,'environment.json'),'w','n','UTF-8');
fprintf(fid,'%s',jsonencode(report,PrettyPrint=true)); fclose(fid);
disp(jsonencode(report,PrettyPrint=true));
if ~all(structfun(@(x)x.passed,report.smoke))
    error('LPAM:DependencyCheckFailed','See results/environment/environment.json');
end
end
function result=failed(err)
result=struct('passed',false,'identifier',err.identifier,'message',err.message);
end
