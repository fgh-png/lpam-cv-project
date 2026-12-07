function audit_flat_psnr_numerics()
% Sensitivity analysis only; official scores and tested methods unchanged.
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
d=load(fullfile(root,'results','visibility_fresh_pair1_native','intermediates.mat'));
cfg0=jsondecode(fileread(fullfile(root,'configs','geometry_selection_v1.json')));
study=jsondecode(fileread(fullfile(root,'configs','geometry_visibility_v2.json')));rows=struct([]);
for k=1:4
    if k==1,label='lpam';a=d.a1;b=d.b1;x=d.corrected1;y=d.corrected2;
    elseif k==4,label='seam_only';[a,b,x,y]=geometry_selection_lpam(d.warp1,d.warp2,d.a0,d.b0,0,cfg0);
    else
        group=study.groups(k-1);label=group.label;cfg=cfg0;fields=fieldnames(group);for f=1:numel(fields),cfg.(fields{f})=group.(fields{f});end
        [a,b,x,y]=geometry_visibility_lpam(d.warp1,d.warp2,d.a0,d.b0,study.lambda,cfg);
    end
    A=imfill(rgb2gray(x)>0,'holes');C=A&imfill(rgb2gray(y)>0,'holes');[ys,xs]=find(imdilate(a,strel('diamond',1))&A&b);idx=sub2ind(size(C),ys,xs);
    area=conv2(ones(size(C)),ones(21),'same');delta=(x-y).*C;mse=conv2(sum(delta.^2,3),ones(21),'same')./(3*area);p=-10*log10(mse(idx));
    finite=p(isfinite(p));official=p;official(isinf(official))=100;official(isnan(official))=0;
    rows=[rows,struct('source','015','mode',label,'samples',numel(p),'infinite_samples',nnz(isinf(p)), ...
        'finite_above100',nnz(isfinite(p)&p>100),'finite_above200',nnz(isfinite(p)&p>200), ...
        'maximum_finite_psnr',max(finite),'median_finite_psnr',median(finite),'official_mean_psnr',mean(official), ...
        'all_samples_capped_at100_mean_psnr',mean(min(official,100)))]; %#ok<AGROW>
    fprintf('PSNR NUMERIC %s finite>100=%d max=%.1f official=%.5f uniformcap=%.5f\n',label,nnz(isfinite(p)&p>100),max(finite),mean(official),mean(min(official,100)));
end
fid=fopen(fullfile(root,'analysis','fresh015_psnr_numerics.json'),'w');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
end
