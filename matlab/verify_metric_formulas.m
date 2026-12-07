function verify_metric_formulas()
% Independent formula reconstruction on the SAME historical seam samples.
% Uses Gaussian filtering and SSIM's closed-form equation, not ssim/psnr calls.
root=fileparts(fileparts(mfilename('fullpath')));rows=struct([]);
for id=1:20
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    row=struct('pair',id);
    row.initial=reconstruct(d.warp1,d.warp2,d.a0,d.b0,d.score0);
    row.corrected=reconstruct(d.corrected1,d.corrected2,d.a1,d.b1,d.score1);
    rows=[rows,row]; %#ok<AGROW>
    fprintf('METRIC FORMULA CHECK %d/20\n',id);
end
result=struct('rows',rows,'scope','Local code-formula agreement; not a check against author reference images or per-pair scores.');
fid=fopen(fullfile(root,'analysis','metric_formula_verification.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));fclose(fid);
assert(all(arrayfun(@(r)max([r.initial.absolute_error,r.corrected.absolute_error])<1e-8,rows)),'Formula mismatch; inspect diagnostic JSON');
end
function out=reconstruct(x,y,a,b,reference)
C=imfill(rgb2gray(x)>0,'holes') & imfill(rgb2gray(y)>0,'holes');
validA=imfill(rgb2gray(x)>0,'holes');
[yy,xx]=find(imdilate(a,strel('diamond',1)) & validA & b);
q=zeros(numel(yy),4); specials=zeros(1,4);clipped=0;
for i=1:numel(yy)
    iy=max(1,yy(i)-10):min(size(x,1),yy(i)+10);ix=max(1,xx(i)-10):min(size(x,2),xx(i)+10);
    clipped=clipped+(numel(iy)<21||numel(ix)<21);
    u=x(iy,ix,:).*C(iy,ix);v=y(iy,ix,:).*C(iy,ix);diff=u-v;
    q(i,1)=mean(vecnorm(diff,2,3),'all');
    q(i,2)=-10*log10(mean(diff.^2,'all'));
    q(i,3)=mean(arrayfun(@(ch)ssim_formula(u(:,:,ch),v(:,:,ch)),1:3));
    uu=u(:)-mean(u,'all');vv=v(:)-mean(v,'all');N=numel(u);
    % Sample std implies (N-1)/N scaling of the usual correlation coefficient.
    q(i,4)=.5*(1-sum(uu.*vv)/sqrt(sum(uu.^2)*sum(vv.^2))*(N-1)/N);
end
specials=sum(~isfinite(q),1);q(q==Inf)=100;q(isnan(q))=0;
out=struct('metrics',mean(q,1),'reference',reference,'absolute_error',abs(mean(q,1)-reference), ...
    'seam_samples',numel(yy),'clipped_windows',clipped,'special_values',specials);
end
function value=ssim_formula(x,y)
sigma=1.5;t=-5:5;g=exp(-t.^2/(2*sigma^2));g=g/sum(g);
blur=@(v)imfilter(imfilter(v,g,'replicate','conv'),g','replicate','conv');
mx=blur(x);my=blur(y);vx=max(blur(x.^2)-mx.^2,0);vy=max(blur(y.^2)-my.^2,0);
covariance=blur(x.*y)-mx.*my;
map=((2*mx.*my+.01^2).*(2*covariance+.03^2))./ ...
    ((mx.^2+my.^2+.01^2).*(vx+vy+.03^2));
value=mean(map,'all');
end
