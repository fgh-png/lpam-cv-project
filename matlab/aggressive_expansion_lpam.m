function [a,b,x,y,log,geometry]=aggressive_expansion_lpam(x,y,initA,initB,mode,cfg)
% Explore all detected regions without risk/geometry/core-quality gates.
% Candidate competition uses the same incoming state, including margin zero.
a=initA;b=initB;log=struct([]);A=imfill(rgb2gray(x)>0,'holes');C=A&imfill(rgb2gray(y)>0,'holes');
observe=nargout>=6;geometry=struct('map_fold_fraction',0,'map_displacement_p95',0,'evaluated_pixels',nnz(imerode(a,strel('diamond',1))&A));
if observe,[mapx,mapy]=meshgrid(1:size(x,2),1:size(x,1));originx=mapx;originy=mapy;end
[yy,xx]=find(imdilate(initA,strel('diamond',1))&A&initB);
[err,boxes]=evalQualityofSeam(x,y,C,[yy,xx],21);
if isempty(err)||max(err)<=1.5*mean(err),return;end
marked=false(size(C));boxes=boxes(err>=graythresh(err),:);
for k=1:size(boxes,1),r=boxes(k,:);marked(r(1):r(2),r(3):r(4))=true;end
[L,n]=bwlabel(imclose(marked,strel('square',10)));isbest=startsWith(mode,'best');
if strcmp(mode,'best0'),margins=0;
elseif strcmp(mode,'best32'),margins=cfg.best32_margins(:)';
elseif strcmp(mode,'best64'),margins=cfg.best64_margins(:)';
else,margins=[0,str2double(extractAfter(mode,'fixed'))];end
current=panorama_seam_ssim_fast(x,y,a,b);
for k=1:n
    [ys,xs]=find(L==k);core=[min(ys),max(ys),min(xs),max(xs)];
    qbefore=current;bestq=current;selected=-1;chosen=core;u=[];v=[];ca=[];cb=[];trials=struct([]);
    for margin=margins
        r=[max(1,core(1)-margin),min(size(C,1),core(2)+margin),max(1,core(3)-margin),min(size(C,2),core(4)+margin)];
        iy=r(1):r(2);ix=r(3):r(4);valid=margin==0||all(C(iy,ix),'all');
        t=struct('margin',margin,'valid',valid,'seam_ssim',NaN,'fold_fraction',NaN,'gradient_p95',NaN,'boundary_label_changes',0);
        if valid
            if margin==0,mask=initA(iy,ix);maskb=initB(iy,ix);taper=false;
            else,mask=a(iy,ix);maskb=b(iy,ix);taper='ownership';end
            [p,q,stat,f]=realign_context_boundary(x,y,r,mask,false,taper);
            [ma,mb]=patchSeamEstimation(p,q,mask,maskb);
            assert(all(isfinite(p),'all')&&~any(ma&mb,'all'),'Invalid candidate');
            if margin>0
                edge=false(size(ma));edge([1,end],:)=true;edge(:,[1,end])=true;
                t.boundary_label_changes=nnz(ma(edge)~=mask(edge))+nnz(mb(edge)~=maskb(edge));
                assert(t.boundary_label_changes==0&&stat.max_owned_perimeter_displacement<1e-12,'Invalid expanded perimeter');
            end
            X=x;Y=y;AA=a;BB=b;X(iy,ix,:)=p;Y(iy,ix,:)=q;AA(iy,ix)=ma;BB(iy,ix)=mb;
            s=panorama_seam_ssim_fast(X,Y,AA,BB);t.seam_ssim=s;
            t.fold_fraction=mean(f.jacobian<=0,'all');g=sort(f.gradient_norm(:));t.gradient_p95=g(max(1,ceil(.95*numel(g))));
            accept=~isbest || (margin==0&&isfinite(s)&&s>=bestq-1e-12) || (margin>0&&isfinite(s)&&s>bestq+1e-12);
            if accept
                selected=margin;chosen=r;bestq=s;u=p;v=q;ca=ma;cb=mb;
                if observe,chosenflow=f;end
            end
        end
        trials=[trials,t]; %#ok<AGROW>
    end
    if selected>=0
        iy=chosen(1):chosen(2);ix=chosen(3):chosen(4);
        if observe
            [gx,gy]=meshgrid(1:numel(ix),1:numel(iy));
            sx=min(max(gx+chosenflow.ux,1),numel(ix));sy=min(max(gy+chosenflow.uy,1),numel(iy));
            newx=interp2(mapx(iy,ix),sx,sy,'bicubic');newy=interp2(mapy(iy,ix),sx,sy,'bicubic');
            mapx(iy,ix)=newx;mapy(iy,ix)=newy;
        end
        x(iy,ix,:)=u;y(iy,ix,:)=v;a(iy,ix)=ca;b(iy,ix)=cb;current=bestq;
    end
    if isbest,assert(current>=qbefore-1e-12,'Greedy score regression');end
    row=struct('core',core,'support',chosen,'selected_margin',selected,'seam_before',qbefore,'seam_after',current,'trials',trials);
    log=[log,row]; %#ok<AGROW>
end
if observe
    [xx,xy]=gradient(mapx);[yx,yy]=gradient(mapy);J=xx.*yy-xy.*yx;
    valid=imerode(a,strel('diamond',1))&A;N=nnz(valid);
    displacement=sort(hypot(mapx(valid)-originx(valid),mapy(valid)-originy(valid)));
    if N>0,fold=nnz(J(valid)<=0)/N;p95=displacement(max(1,ceil(.95*N)));else,fold=NaN;p95=NaN;end
    geometry=struct('map_fold_fraction',fold,'map_displacement_p95',p95,'evaluated_pixels',N);
end
end
