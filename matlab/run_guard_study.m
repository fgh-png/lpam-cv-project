function run_guard_study(pair_ids)
% Reuse cached native aligned inputs: paired, deterministic LPAM comparison.
if nargin<1, pair_ids=1:20; end
root=fileparts(fileparts(mfilename('fullpath')));
repo=fullfile(root,'third_party','LPAM_seam-cutting-main');
addpath(genpath(repo));
out=fullfile(root,'results','guard_study_v1');
if ~isfolder(out), mkdir(out); end
for id=pair_ids
    dest=fullfile(out,sprintf('pair%d',id));
    assert(~isfile(fullfile(dest,'run.json')),'Refusing overwrite: %s',dest);
    if ~isfolder(dest), mkdir(dest); end
    src=fullfile(root,'results',sprintf('baseline_pair%d_native',id),'intermediates.mat');
    d=load(src);
    modes={'audit','quality','boundary','combined'};
    row=struct('pair',id,'status','running','source_cache',src);
    seam=imdilate(d.a0,strel('diamond',1)) & d.b0 & ...
        imfill(imbinarize(rgb2gray(d.warp1),0),'holes');
    C=imfill(imbinarize(rgb2gray(d.warp1),0),'holes') & ...
        imfill(imbinarize(rgb2gray(d.warp2),0),'holes');
    [ys,xs]=find(seam); pts=[ys,xs];
    row.initial_fixed_ssim=1-mean(evalQualityofSeam(d.warp1,d.warp2,C,pts,21));
    row.reference_fixed_ssim=1-mean(evalQualityofSeam(d.corrected1,d.corrected2,C,pts,21));
    for j=1:numel(modes)
        mode=modes{j}; rng(0); timer=tic;
        [a,b,w1,w2,patches]=seam_improving_guarded(d.warp1,d.warp2,d.a0,d.b0,mode);
        secs=toc(timer);
        if strcmp(mode,'audit')
            row.audit_max_image_error=max([max(abs(w1-d.corrected1),[],'all'),max(abs(w2-d.corrected2),[],'all')]);
            row.audit_mask_errors=nnz(a~=d.a1)+nnz(b~=d.b1);
            assert(row.audit_max_image_error<1e-10 && row.audit_mask_errors==0, ...
                'Instrumented clone differs from upstream on pair %d',id);
        end
        [composite,score]=seamBlending(w1,w2,a,b);
        assert(all(isfinite(composite(:))),'Nonfinite output');
        assert(~any(a&b,'all'),'Overlapping source masks');
        s=struct('metrics',score,'fixed_initial_seam_ssim', ...
            1-mean(evalQualityofSeam(w1,w2,C,pts,21)), ...
            'seconds_including_gate_diagnostics',secs,'patches',patches, ...
            'accepted',sum([patches.accepted]),'proposed',numel(patches), ...
            'added_coverage_pixels',nnz((a|b)&~(d.a0|d.b0)), ...
            'lost_coverage_pixels',nnz((d.a0|d.b0)&~(a|b)));
        row.(mode)=s;
        imwrite(min(max(composite,0),1),fullfile(dest,[mode '.png']));
        if strcmp(mode,'combined')
            imwrite(a,fullfile(dest,'combined_mask_a.png'));
            imwrite(b,fullfile(dest,'combined_mask_b.png'));
        end
    end
    row.status='completed';
    fid=fopen(fullfile(dest,'run.json'),'w','n','UTF-8');
    fprintf(fid,'%s',jsonencode(row,PrettyPrint=true)); fclose(fid);
    fprintf('GUARD STUDY CHECKPOINT %d: audit verified, complete\n',id);
end
end
