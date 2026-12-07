function run_interaction_study(ids)
if nargin<1,ids=[4,20];end
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
basecfg=jsondecode(fileread(fullfile(root,'configs','adaptive_support_v1.json')));
out=fullfile(root,'results','interaction_ablation_batched_v1');if ~isfolder(out),mkdir(out);end
for id=ids
    dest=fullfile(out,sprintf('pair%d',id));if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
    [y,x]=find(imdilate(d.a0,strel('diamond',1))&d.b0&imfill(rgb2gray(d.warp1)>0,'holes'));
    row=struct('pair',id,'status','running','reference_metrics',d.score1,'initial_metrics',d.score0);
    modes={'control','protect','seam','both','gate_only'};
    for j=1:5
        cfg=basecfg;cfg.protect_previous=ismember(j,[2,4]);cfg.check_final_seam=ismember(j,[3,4,5]);
        if j==5,cfg.candidate_margins_pixels=[];end
        timer=tic;[a,b,w1,w2,regions]=adaptive_support_lpam(d.warp1,d.warp2,d.a0,d.b0,'adaptive',cfg);seconds=toc(timer);
        [~,score]=panorama_seam_ssim_fast(w1,w2,a,b);img=w1.*a+w2.*b;
        if j==1
            old=fullfile(root,'results','adaptive_support_development_v1',sprintf('pair%d',id));
            assert(isequal(im2uint8(min(max(img,0),1)),imread(fullfile(old,'adaptive.png'))),'v1 control image mismatch');
            assert(isequal(a,logical(imread(fullfile(old,'adaptive_a.png'))))&&isequal(b,logical(imread(fullfile(old,'adaptive_b.png')))),'v1 control mask mismatch');
        end
        if cfg.check_final_seam&&~isempty(regions)
            for k=1:numel(regions)
                assert(regions(k).global_seam_after>=regions(k).global_seam_before-1e-12,'Transaction SSIM regression');
            end
        end
        assert(~any(a&b,'all')&&all(isfinite(img),'all'),'Invalid output');
        fixedq=panorama_seam_ssim_fast(w1,w2,a,b,C,[y,x]);
        if j==1
            v1=jsondecode(fileread(fullfile(old,'run.json')));
            assert(abs(fixedq-v1.adaptive.fixed_original_seam_ssim)<1e-10,'Fixed-support batched scorer mismatch');
            assert(max(abs(score(:)-v1.adaptive.metrics(:)))<1e-10,'Four-metric batched scorer mismatch');
        end
        s=struct('config',cfg,'metrics',score,'fixed_initial_seam_ssim',fixedq, ...
            'seconds_including_selection',seconds,'regions',regions, ...
            'added_coverage_pixels',nnz((a|b)&~(d.a0|d.b0)),'lost_coverage_pixels',nnz((d.a0|d.b0)&~(a|b)));
        row.(modes{j})=s;
        imwrite(min(max(img,0),1),fullfile(dest,[modes{j} '.png']));
        imwrite(a,fullfile(dest,[modes{j} '_a.png']));imwrite(b,fullfile(dest,[modes{j} '_b.png']));
        fprintf('INTERACTION %d %s COMPLETE\n',id,modes{j});
    end
    row.status='completed';fid=fopen(fullfile(dest,'run.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
end
end
