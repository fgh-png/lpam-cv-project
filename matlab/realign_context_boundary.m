function [out1,out2,stats,flow]=realign_context_boundary(im1,im2,box,mask,context,taper)
% Course-project hypothesis: expand flow-estimation context, then constrain
% displacement to zero on the original write-back perimeter. Same SIFT Flow.
% box=[y1 y2 x1 x2] in full aligned-image coordinates; mask is core source A.
% Upstream SIFT Flow constants are preserved; no upstream file is modified.
h=box(2)-box(1)+1;w=box(4)-box(3)+1;
margin=0;if context,margin=max(12,ceil(.25*min(h,w)));end
r=[max(1,box(1)-margin),min(size(im1,1),box(2)+margin), ...
   max(1,box(3)-margin),min(size(im1,2),box(4)+margin)];
c1=im1(r(1):r(2),r(3):r(4),:);c2=im2(r(1):r(2),r(3):r(4),:);
para=struct('alpha',510,'d',10200,'gamma',1.275,'nlevels',4, ...
    'wsize',2,'topwsize',10,'nTopIterations',60,'nIterations',30);
s1=mexDenseSIFT(c1,3,1);s2=mexDenseSIFT(c2,3,1);
[vx,vy]=SIFTflowc2f(s2,s1,para);
iy=(box(1):box(2))-r(1)+1;ix=(box(3):box(4))-r(3)+1;
vx=vx(iy,ix);vy=vy(iy,ix);
[X,Y]=meshgrid(1:w,1:h);
orth=[1,0];
if all(mask(:,end)),orth=[-1,0];end
if all(mask(1,:)),orth=[0,1];end
if all(mask(end,:)),orth=[0,-1];end
corners=orth*[0,0,w-1,w-1;0,h-1,0,h-1];
t=(orth(1)*(X-1)+orth(2)*(Y-1)-min(corners))/max(eps,max(corners)-min(corners));
weight=1./(1+exp(-8*(t-.5)));
edge=false(h,w);edge([1,end],:)=true;edge(:,[1,end])=true;
if ~isequal(taper,false)
    % Smoothstep has zero value AND zero first derivative at the boundary.
    if ischar(taper) && strcmp(taper,'ownership')
        % Only source-A-owned perimeter pixels are actually written from A.
        % Pin those pixels; avoid suppressing useful flow on source-B edges.
        dist=bwdist(edge & mask);
    else
        dist=min(cat(3,X-1,w-X,Y-1,h-Y),[],3);
    end
    width=max(1,min(10,floor((min(h,w)-1)/4)));
    q=min(max(dist/width,0),1);weight=weight.*(3*q.^2-2*q.^3);
end
ux=vx.*weight;uy=vy.*weight;
sx=min(max(X+ix(1)-1+ux,1),size(c1,2));
sy=min(max(Y+iy(1)-1+uy,1),size(c1,1));
out1=zeros(h,w,3);
for ch=1:3,out1(:,:,ch)=interp2(c1(:,:,ch),sx,sy,'bicubic');end
out2=im2(box(1):box(2),box(3):box(4),:);
[uxx,uxy]=gradient(ux);[uyx,uyy]=gradient(uy);
J=(1+uxx).*(1+uyy)-uxy.*uyx;
flow=struct('ux',ux,'uy',uy,'jacobian',J, ...
    'gradient_norm',sqrt(uxx.^2+uxy.^2+uyx.^2+uyy.^2));
original=im1(box(1):box(2),box(3):box(4),:);
delta=abs(out1-original);edge3=repmat(edge,1,1,3);
stats=struct('context',context,'taper',taper,'margin',margin, ...
    'core_size',[h,w],'context_size',size(c1), ...
    'max_perimeter_displacement',max(hypot(ux(edge),uy(edge))), ...
    'max_perimeter_rgb_change',max(delta(edge3)), ...
    'max_owned_perimeter_displacement',max([0;hypot(ux(edge&mask),uy(edge&mask))]), ...
    'nonpositive_jacobian_fraction',mean(J<=0,'all'), ...
    'minimum_jacobian',min(J,[],'all'));
end
