function audit_metric_protocol(prefix)
% Supplemental standard-RMSE and seam sample counts. Never replace upstream.
if nargin<1, prefix='baseline'; end
root=fileparts(fileparts(mfilename('fullpath')));
rows=struct('pair',{},'initial',{},'corrected',{});
for id=1:20
    src=fullfile(root,'results',sprintf('%s_pair%d_native',prefix,id),'intermediates.mat');
    if ~isfile(src), continue; end
    d=load(src);
    rows(end+1)=struct('pair',id, ...
        'initial',score(d.warp1,d.warp2,d.a0,d.b0), ...
        'corrected',score(d.corrected1,d.corrected2,d.a1,d.b1)); %#ok<AGROW>
end
fid=fopen(fullfile(root,'analysis',[prefix '_metric_audit.json']),'w','n','UTF-8');
fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true)); fclose(fid);
end

function s=score(im1,im2,a,b)
A=imfill(imbinarize(rgb2gray(im1),0),'holes');
B=imfill(imbinarize(rgb2gray(im2),0),'holes'); C=A&B;
[yy,xx]=find(imdilate(a,strel('diamond',1))&A&b);
r=zeros(numel(yy),1); l2=r; valid=r;
for k=1:numel(yy)
    iy=max(1,yy(k)-10):min(size(C,1),yy(k)+10);
    ix=max(1,xx(k)-10):min(size(C,2),xx(k)+10);
    mask=C(iy,ix); delta=(im1(iy,ix,:)-im2(iy,ix,:)).*mask;
    r(k)=sqrt(mean(delta.^2,'all'));
    l2(k)=mean(sqrt(sum(delta.^2,3)),'all');
    valid(k)=mean(mask,'all');
end
s=struct('seam_pixels',numel(yy),'standard_patch_rmse',mean(r), ...
    'mean_rgb_l2',mean(l2),'mean_patch_overlap_fraction',mean(valid), ...
    'patches_with_under_half_overlap',nnz(valid<0.5));
end
