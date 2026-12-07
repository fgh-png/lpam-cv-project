function run_aggressive_study(ids)
if nargin<1,ids=[4,20,6];end
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg=jsondecode(fileread(fullfile(root,'configs','aggressive_expansion_v1.json')));
out=fullfile(root,'results','aggressive_expansion_v1');if ~isfolder(out),mkdir(out);end
for id=ids
    dest=fullfile(out,sprintf('pair%d',id));if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
    [yy,xx]=find(imdilate(d.a0,strel('diamond',1))&d.b0&imfill(rgb2gray(d.warp1)>0,'holes'));
    row=struct('pair',id,'status','running','config',cfg,'lpam_metrics',d.score1,'initial_metrics',d.score0);
    for j=1:numel(cfg.groups)
        mode=cfg.groups{j};timer=tic;
        [a,b,x,y,regions]=aggressive_expansion_lpam(d.warp1,d.warp2,d.a0,d.b0,mode,cfg);
        secs=toc(timer);[~,metrics]=panorama_seam_ssim_fast(x,y,a,b);img=x.*a+y.*b;
        assert(all(isfinite(img),'all')&&~any(a&b,'all'),'Invalid panorama');
        if strcmp(mode,'fixed16'),old=fullfile(root,'results','adaptive_support_development_v1',sprintf('pair%d',id));prefix='fixed';
        elseif strcmp(mode,'best0'),old=fullfile(root,'results','interaction_ablation_batched_v1',sprintf('pair%d',id));prefix='gate_only';
        else,old='';end
        if ~isempty(old)
            prev=jsondecode(fileread(fullfile(old,'run.json')));
            assert(max(abs(metrics(:)-prev.(prefix).metrics(:)))<1e-10,'Reference metric mismatch');
            assert(isequal(im2uint8(min(max(img,0),1)),imread(fullfile(old,[prefix '.png']))),'Reference image mismatch');
            assert(isequal(a,logical(imread(fullfile(old,[prefix '_a.png']))))&&isequal(b,logical(imread(fullfile(old,[prefix '_b.png'])))),'Reference mask mismatch');
        end
        row.(mode)=struct('metrics',metrics,'fixed_initial_seam_ssim',panorama_seam_ssim_fast(x,y,a,b,C,[yy,xx]), ...
            'seconds_including_selection',secs,'regions',regions,'added_coverage',nnz((a|b)&~(d.a0|d.b0)),'lost_coverage',nnz((d.a0|d.b0)&~(a|b)));
        imwrite(min(max(img,0),1),fullfile(dest,[mode '.png']));imwrite(a,fullfile(dest,[mode '_a.png']));imwrite(b,fullfile(dest,[mode '_b.png']));
        fprintf('AGGRESSIVE %d %s COMPLETE\n',id,mode);
    end
    row.status='completed';fid=fopen(fullfile(dest,'run.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
end
end
