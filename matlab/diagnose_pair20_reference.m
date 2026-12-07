function diagnose_pair20_reference()
% Controlled one-step counterfactual: same current state, candidate vs fallback.
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
d=load(fullfile(root,'results','paper_vlfeat_pair20_native','intermediates.mat'));
run=jsondecode(fileread(fullfile(root,'results','interaction_ablation_batched_v1','pair20','run.json')));
x=d.warp1;y=d.warp2;a=d.a0;b=d.b0;
for k=1:numel(run.both.regions)
    g=run.both.regions(k);core=g.core;iy=core(1):core(2);ix=core(3):core(4);
    [u,v]=realignmentviaSIFTflow(x(iy,ix,:),y(iy,ix,:),d.a0(iy,ix));
    [ca,cb]=patchSeamEstimation(u,v,d.a0(iy,ix),d.b0(iy,ix));
    if g.selected_margin>0&&~g.skipped
        before=panorama_seam_ssim_fast(x,y,a,b);
        xx=x;yy=y;aa=a;bb=b;xx(iy,ix,:)=u;yy(iy,ix,:)=v;aa(iy,ix)=ca;bb(iy,ix)=cb;
        fallback=panorama_seam_ssim_fast(xx,yy,aa,bb);
        r=g.support;sy=r(1):r(2);sx=r(3):r(4);
        [cu,cv]=realign_context_boundary(x,y,r,a(sy,sx),false,'ownership');
        [ma,mb]=patchSeamEstimation(cu,cv,a(sy,sx),b(sy,sx));
        xx=x;yy=y;aa=a;bb=b;xx(sy,sx,:)=cu;yy(sy,sx,:)=cv;aa(sy,sx)=ma;bb(sy,sx)=mb;
        candidate=panorama_seam_ssim_fast(xx,yy,aa,bb);
        evidence=struct('pair',20,'region',k,'same_current_state_ssim',before, ...
            'original_size_fallback_ssim',fallback,'expanded_candidate_ssim',candidate, ...
            'interpretation','Candidate vs current and candidate vs fallback are different tests. No policy is changed by this diagnostic.');
        fid=fopen(fullfile(root,'analysis','pair20_reference_counterfactual.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(evidence,PrettyPrint=true));fclose(fid);
        disp(jsonencode(evidence));return;
    end
    if ~g.skipped,x(iy,ix,:)=u;y(iy,ix,:)=v;a(iy,ix)=ca;b(iy,ix)=cb;end
end
end
