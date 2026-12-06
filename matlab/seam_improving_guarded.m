function [As2,Bs2,img1,img2,audit] = seam_improving_guarded(img1,img2,As,Bs,mode)
% Experimental LPAM acceptance gate, derived from upstream seamImproving.m.
% Keep extraction, SIFT flow and graph cut unchanged. audit mode must match
% upstream exactly. This is a course-project hypothesis, not a proven advance.
assert(ismember(mode,{'audit','quality','boundary','combined'}));
As2=As; Bs2=Bs;
audit=struct('bbox',{},'quality_before',{},'quality_after',{}, ...
    'boundary_before',{},'boundary_after',{},'quality_ok',{}, ...
    'boundary_ok',{},'accepted',{},'seam_points',{});
A=imfill(imbinarize(rgb2gray(img1),0),'holes');
B=imfill(imbinarize(rgb2gray(img2),0),'holes'); C=A&B;
seam=imdilate(As,strel('diamond',1)) & A & Bs;
[ys,xs]=find(seam); pts=[ys,xs];
[err,boxes]=evalQualityofSeam(img1,img2,C,pts,21);
if isempty(err) || max(err)<=1.5*mean(err), return; end
boxes=boxes(err>=graythresh(err),:);
marked=false(size(C));
for k=1:size(boxes,1)
    r=boxes(k,:); marked(r(1):r(2),r(3):r(4))=true;
end
[L,n]=bwlabel(imclose(marked,strel('square',10)));
for k=1:n
    [yy,xx]=find(L==k); r=[min(yy),max(yy),min(xx),max(xx)];
    iy=r(1):r(2); ix=r(3):r(4);
    c1=img1(iy,ix,:); c2=img2(iy,ix,:);
    % Preserve original upstream mask semantics, even when boxes overlap.
    s1=As(iy,ix); s2=Bs(iy,ix);
    [w1,w2]=realignmentviaSIFTflow(c1,c2,s1);
    [a,b]=patchSeamEstimation(w1,w2,s1,s2);
    % Use the SAME original seam points and overlap support for acceptance.
    % This avoids moving the candidate seam to an easier region to pass.
    local_pts=pts(pts(:,1)>=r(1)&pts(:,1)<=r(2)& ...
        pts(:,2)>=r(3)&pts(:,2)<=r(4),:)-[r(1)-1,r(3)-1];
    fixed=C(iy,ix);
    eb=evalQualityofSeam(c1,c2,fixed,local_pts,21);
    ea=evalQualityofSeam(w1,w2,fixed,local_pts,21);
    qb=mean(eb); qa=mean(ea);
    old=img1.*As2+img2.*Bs2;
    candidate=w1.*a+w2.*b;
    before=boundary_jump(old,old(iy,ix,:),r);
    after=boundary_jump(old,candidate,r);
    quality_ok=~isempty(eb)&&isfinite(qa)&&qa<=qb+1e-12;
    % Prespecified engineering tolerance, not tuned to these images.
    boundary_ok=isfinite(after)&&after<=1.05*before+1e-4;
    accept=strcmp(mode,'audit') || (strcmp(mode,'quality')&&quality_ok) || ...
        (strcmp(mode,'boundary')&&boundary_ok) || ...
        (strcmp(mode,'combined')&&quality_ok&&boundary_ok);
    audit(end+1)=struct('bbox',r,'quality_before',qb,'quality_after',qa, ...
        'boundary_before',before,'boundary_after',after, ...
        'quality_ok',quality_ok,'boundary_ok',boundary_ok, ...
        'accepted',accept,'seam_points',size(local_pts,1)); %#ok<AGROW>
    if accept
        As2(iy,ix)=a; Bs2(iy,ix)=b;
        img1(iy,ix,:)=w1; img2(iy,ix,:)=w2;
    end
end
end

function v=boundary_jump(canvas,patch,r)
% Mean RGB Euclidean jump across the correction-box perimeter.
z=[]; h=size(canvas,1); w=size(canvas,2); iy=r(1):r(2); ix=r(3):r(4);
if r(1)>1, z=[z;reshape(patch(1,:,:)-canvas(r(1)-1,ix,:),[],3)]; end
if r(2)<h, z=[z;reshape(patch(end,:,:)-canvas(r(2)+1,ix,:),[],3)]; end
if r(3)>1, z=[z;reshape(patch(:,1,:)-canvas(iy,r(3)-1,:),[],3)]; end
if r(4)<w, z=[z;reshape(patch(:,end,:)-canvas(iy,r(4)+1,:),[],3)]; end
if isempty(z), v=0; else, v=mean(sqrt(sum(z.^2,2))); end
end
