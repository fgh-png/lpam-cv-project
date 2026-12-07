function [q,metrics]=panorama_seam_ssim_fast(x,y,a,b,fixedC,points)
% Batch the SAME independent 21x21 RGB-channel SSIM samples as seamBlending.
% Replicate padding is applied inside each patch, not across the panorama.
% Verify against recorded upstream scores before using for selection.
A=imfill(rgb2gray(x)>0,'holes');C=A&imfill(rgb2gray(y)>0,'holes');
if nargin>=6,C=fixedC;ys=points(:,1);xs=points(:,2);
else,[ys,xs]=find(imdilate(a,strel('diamond',1))&A&b);end
H=size(x,1);W=size(x,2);
scores=zeros(numel(ys),1);normal=find(ys>10&ys<=H-10&xs>10&xs<=W-10);
extra=zeros(numel(ys),3);
t=-5:5;g=exp(-t.^2/4.5);g=g/sum(g);
blur=@(v)imfilter(imfilter(v,g,'replicate','conv'),g','replicate','conv');
[dy,dx]=ndgrid(-10:10,-10:10);offset=dy+dx*H;
for start=1:128:numel(normal)
    ids=normal(start:min(start+127,numel(normal)));N=numel(ids);
    centers=ys(ids)+(xs(ids)-1)*H;
    pixel=reshape(offset,[441,1,1])+reshape(centers,[1,1,N]);
    idx=pixel+reshape((0:2)*H*W,[1,3,1]);
    mask=reshape(C(pixel),[21,21,1,N]);
    u=reshape(x(idx),[21,21,3,N]).*mask;v=reshape(y(idx),[21,21,3,N]).*mask;
    mu=blur(u);mv=blur(v);vu=max(blur(u.^2)-mu.^2,0);vv=max(blur(v.^2)-mv.^2,0);
    covariance=blur(u.*v)-mu.*mv;
    s=((2*mu.*mv+.0001).*(2*covariance+.0009))./ ...
      ((mu.^2+mv.^2+.0001).*(vu+vv+.0009));
    scores(ids)=reshape(mean(s,[1,2,3]),[],1);
    if nargout>1
        delta=u-v;
        extra(ids,1)=reshape(mean(sqrt(sum(delta.^2,3)),[1,2]),[],1);
        extra(ids,2)=reshape(-10*log10(mean(delta.^2,[1,2,3])),[],1);
        U=reshape(u,[],N);V=reshape(v,[],N);K=size(U,1);
        U=U-mean(U,1);V=V-mean(V,1);
        extra(ids,3)=.5*(1-(sum(U.*V,1)./sqrt(sum(U.^2,1).*sum(V.^2,1)))*(K-1)/K)';
    end
end
for id=find(~(ys>10&ys<=H-10&xs>10&xs<=W-10))'
    iy=max(1,ys(id)-10):min(H,ys(id)+10);ix=max(1,xs(id)-10):min(W,xs(id)+10);
    u=x(iy,ix,:).*C(iy,ix);v=y(iy,ix,:).*C(iy,ix);
    scores(id)=mean(arrayfun(@(ch)ssim(u(:,:,ch),v(:,:,ch)),1:3));
    if nargout>1
        delta=u-v;extra(id,1)=mean(sqrt(sum(delta.^2,3)),'all');
        extra(id,2)=-10*log10(mean(delta.^2,'all'));
        U=u(:)-mean(u,'all');V=v(:)-mean(v,'all');K=numel(U);
        extra(id,3)=.5*(1-sum(U.*V)/sqrt(sum(U.^2)*sum(V.^2))*(K-1)/K);
    end
end
scores(scores==Inf)=100;scores(isnan(scores))=0;q=mean(scores);
if nargout>1,extra(extra==Inf)=100;extra(isnan(extra))=0;metrics=[mean(extra(:,1)),mean(extra(:,2)),q,mean(extra(:,3))];end
end
