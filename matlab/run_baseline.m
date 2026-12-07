function result = run_baseline(pair_id, max_width, run_name, feature_backend, input_paths)
% Execute pristine upstream functions and record literal vs corrected assembly.
if nargin<1, pair_id='10'; end
if nargin<2, max_width=0; end
if nargin<3, run_name=['pair_' char(string(pair_id)) '_' char(datetime('now','Format','yyyyMMdd_HHmmss'))]; end
if nargin<4, feature_backend='matlab'; end
assert(ismember(feature_backend,{'matlab','vlfeat_paper'}));
assert(~contains(run_name,{'/','\','..'}),'run_name must be a simple directory name');
root=fileparts(fileparts(mfilename('fullpath')));
repo=fullfile(root,'third_party','LPAM_seam-cutting-main');
addpath(repo, fullfile(repo,'modelspecific'), fullfile(repo,'maxflow-v3.03.src'), ...
    fullfile(repo,'SIFTflow'), fullfile(repo,'SIFTflow','mexDenseSIFT'), ...
    fullfile(repo,'SIFTflow','mexDiscreteFlow'));
out=fullfile(root,'results',run_name);
assert(~isfolder(out),'Refusing to overwrite existing experiment: %s',out); mkdir(out);
diary(fullfile(out,'console.log')); cleanup=onCleanup(@()diary('off'));
result=struct('pair_id',char(string(pair_id)),'status','running', ...
    'release',version('-release'),'max_width',max_width,'rng_seed',0);
try
    if nargin>=5
        assert(iscell(input_paths)&&numel(input_paths)==2,'Expected explicit left/right paths');
        result.inputs=input_paths;
    else
        left=dir(fullfile(repo,'Imgs',[char(string(pair_id)) '_l.*']));
        right=dir(fullfile(repo,'Imgs',[char(string(pair_id)) '_r.*']));
        assert(numel(left)==1 && numel(right)==1,'Expected one left/right image');
        result.inputs={fullfile(left.folder,left.name),fullfile(right.folder,right.name)};
    end
    img1=im2double(imread(result.inputs{1})); img2=im2double(imread(result.inputs{2}));
    result.original_sizes={size(img1),size(img2)};
    if max_width>0
        scale=min(1,max_width/max(size(img1,2),size(img2,2)));
        img1=imresize(img1,scale); img2=imresize(img2,scale);
    end
    result.working_sizes={size(img1),size(img2)};
    parameters=struct('minPtNum',4,'iterNum',2000,'thDist',0.01);
    result.parameters=parameters; rng(0);
    timer=tic;
    result.feature_backend=feature_backend;
    if strcmp(feature_backend,'vlfeat_paper')
        run(fullfile(root,'third_party','vlfeat-0.9.21','toolbox','vl_setup.m'));
        [warp1,warp2,feature_info]=register_texture_vlfeat(img1,img2,parameters);
        result.features=feature_info;
    else
        [warp1,warp2]=registerTexture(img1,img2,parameters);
    end
    result.seconds.alignment=toc(timer); timer=tic;
    [a0,b0]=seamEstimationInDiff(warp1,warp2);
    result.seconds.initial_seam=toc(timer); timer=tic;
    [a1,b1,corrected1,corrected2]=seamImproving(warp1,warp2,a0,b0);
    result.seconds.local_improvement=toc(timer);
    % The upstream main.m ignores its corrected image outputs in the final line.
    % Save its literal output alongside the corrected-frame assembly. This is
    % an integration correction, not a proposed research improvement.
    [initial,score0]=seamBlending(warp1,warp2,a0,b0);
    [literal,score_literal]=seamBlending(warp1,warp2,a1,b1);
    [corrected,score1]=seamBlending(corrected1,corrected2,a1,b1);
    assert(all(isfinite(corrected(:))),'Nonfinite corrected output');
    result.canvas_size=size(corrected);
    result.changed_image_pixels=sum(any(abs(corrected1-warp1)>1e-10,3),'all')+ ...
        sum(any(abs(corrected2-warp2)>1e-10,3),'all');
    result.changed_mask_pixels=nnz(a1~=a0)+nnz(b1~=b0);
    result.metrics.names={'mean_rgb_l2','patch_psnr','patch_ssim','zncc_distance'};
    result.metrics.initial=score0; result.metrics.literal_upstream=score_literal;
    result.metrics.corrected_frames=score1;
    result.metrics.note=['Upstream seamBlending metrics are local consistency proxies on each output seam, ' ...
        'not full-panorama ground-truth quality. Its first score is mean RGB L2, not standard RMSE.'];
    result.assembly_note=['literal_upstream_main reproduces the final expression of upstream main.m. ' ...
        'lpam_corrected_frames uses the image outputs of seamImproving. No upstream functions modified.'];
    write_image(img1,'input_left.png'); write_image(img2,'input_right.png');
    write_image(warp1,'aligned_left.png'); write_image(warp2,'aligned_right.png');
    write_image(initial,'initial_seam.png'); write_image(literal,'literal_upstream_main.png');
    write_image(corrected,'lpam_corrected_frames.png');
    imwrite(a0,fullfile(out,'mask_a_initial.png')); imwrite(b0,fullfile(out,'mask_b_initial.png'));
    imwrite(a1,fullfile(out,'mask_a_final.png')); imwrite(b1,fullfile(out,'mask_b_final.png'));
    save(fullfile(out,'intermediates.mat'),'parameters','warp1','warp2', ...
        'corrected1','corrected2','a0','b0','a1','b1','score0','score1','score_literal','-v7.3');
    result.status='completed'; write_result(); disp(jsonencode(result,PrettyPrint=true));
catch err
    result.status='failed'; result.error=struct('identifier',err.identifier, ...
        'message',err.message,'stack',err.stack); write_result(); rethrow(err);
end
    function write_image(img,name)
        imwrite(min(max(img,0),1),fullfile(out,name));
    end
    function write_result()
        fid=fopen(fullfile(out,'run.json'),'w','n','UTF-8');
        fprintf(fid,'%s',jsonencode(result,PrettyPrint=true)); fclose(fid);
    end
end
