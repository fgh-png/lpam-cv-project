function audit_fresh_score_support()
% Post-hoc protocol audit only. Does not alter frozen method or selection.
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg0=jsondecode(fileread(fullfile(root,'configs','geometry_selection_v1.json')));rows=struct([]);
for id=1:5
record=jsondecode(fileread(fullfile(root,'results','geometry_visibility_fresh_v2',sprintf('pair%d',id),'run.json')));
if ~strcmp(record.status,'completed'),continue;end
d=load(fullfile(root,'results',sprintf('visibility_fresh_pair%d_native',id),'intermediates.mat'));study=record.study;
for k=0:5
    if k==0,label='lpam';x=d.corrected1;y=d.corrected2;a=d.a1;b=d.b1;expected=d.score1;
    elseif k==5
        label='seam_only';[a,b,x,y]=geometry_selection_lpam(d.warp1,d.warp2,d.a0,d.b0,0,cfg0);expected=record.seam_only_metrics;
    else
        group=study.groups(k);label=group.label;cfg=cfg0;fields=fieldnames(group);for f=1:numel(fields),cfg.(fields{f})=group.(fields{f});end
        [a,b,x,y]=geometry_visibility_lpam(d.warp1,d.warp2,d.a0,d.b0,study.lambda,cfg);expected=record.groups(k).metrics;
    end
    [~,metrics]=panorama_seam_ssim_fast(x,y,a,b);assert(max(abs(metrics(:)-expected(:)))<1e-10,'Audit changed method output scores');
    A=imfill(rgb2gray(x)>0,'holes');C=A&imfill(rgb2gray(y)>0,'holes');[ys,xs]=find(imdilate(a,strel('diamond',1))&A&b);idx=sub2ind(size(C),ys,xs);
    kernel=ones(21);area=conv2(ones(size(C)),kernel,'same');coverage=conv2(double(C),kernel,'same')./area;
    delta=(x-y).*C;errors=conv2(sum(delta.^2,3),kernel,'same')./(area*3);mse=errors(idx);ps=-10*log10(mse);ninf=nnz(isinf(ps));ps(isinf(ps))=100;ps(isnan(ps))=0;
    assert(abs(mean(ps)-metrics(2))<1e-8,'PSNR sample distribution reconstruction failed');
    valid=C(idx)&coverage(idx)>=.9;points=[ys(valid),xs(valid)];strictmetrics=[];
    if ~isempty(points),[~,strictmetrics]=panorama_seam_ssim_fast(x,y,a,b,C,points);end
    rows=[rows,struct('source',record.source,'mode',label,'official_metrics',metrics,'samples',numel(idx),'centers_outside_overlap',nnz(~C(idx)), ...
        'zero_overlap_windows',nnz(coverage(idx)==0),'mean_overlap_fraction',mean(coverage(idx)),'zero_error_windows_capped_100',ninf,'strict_samples',nnz(valid),'strict_metrics',strictmetrics)]; %#ok<AGROW>
    fprintf('SCORE SUPPORT %s %s n=%d capped=%d outside=%d strict=%d\n',record.source,label,numel(idx),ninf,nnz(~C(idx)),nnz(valid));
end
fid=fopen(fullfile(root,'analysis','fresh_score_support_audit_v2.json'),'w');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
end
end
