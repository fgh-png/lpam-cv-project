function [As2,Bs2,img1,img2,log]=adaptive_support_lpam(img1,img2,As,Bs,mode,cfg)
% Full panorama local correction: original, fixed expansion, risk-adaptive.
% Original branch follows upstream mask semantics for exact parity.
assert(ismember(mode,{'original','fixed','adaptive','adaptive_no_geometry'}));
A=imfill(rgb2gray(img1)>0,'holes');B=imfill(rgb2gray(img2)>0,'holes');C=A&B;
[y,x]=find(imdilate(As,strel('diamond',1))&A&Bs);pts=[y,x];
[err,boxes]=evalQualityofSeam(img1,img2,C,pts,21);
As2=As;Bs2=Bs;log=struct([]);touched=false(size(C));
protect=isfield(cfg,'protect_previous')&&cfg.protect_previous;
checkseam=isfield(cfg,'check_final_seam')&&cfg.check_final_seam;
protected=false(size(C));currentq=NaN;
if checkseam,currentq=panorama_seam_ssim_fast(img1,img2,As2,Bs2);end
if isempty(err)||max(err)<=1.5*mean(err),return;end
marked=false(size(C));boxes=boxes(err>=graythresh(err),:);
for k=1:size(boxes,1),r=boxes(k,:);marked(r(1):r(2),r(3):r(4))=true;end
[L,n]=bwlabel(imclose(marked,strel('square',10)));
for k=1:n
    [yy,xx]=find(L==k);core=[min(yy),max(yy),min(xx),max(xx)];
    iy=core(1):core(2);ix=core(3):core(4);
    [base1,base2,~,baseflow]=realign_context_boundary(img1,img2,core,As(iy,ix),false,false);
    [ba,bb]=patchSeamEstimation(base1,base2,As(iy,ix),Bs(iy,ix));
    pp=pts(pts(:,1)>=core(1)&pts(:,1)<=core(2)&pts(:,2)>=core(3)&pts(:,2)<=core(4),:)-[core(1)-1,core(3)-1];
    baseq=1-mean(evalQualityofSeam(base1,base2,C(iy,ix),pp,21));
    basefold=mean(baseflow.jacobian<=0,'all');basegrad=p95(baseflow.gradient_norm);
    risk=basefold>cfg.trigger_fold_fraction||basegrad>cfg.trigger_gradient_p95;
    chosen=core;w1=base1;w2=base2;aa=ba;ab=bb;chosenmargin=0;
    chosenq=NaN;skip=false;skipreason='';
    trials=struct([]);
    if strcmp(mode,'fixed'),margins=cfg.fixed_margin_pixels;
    elseif ~strcmp(mode,'original')&&risk,margins=cfg.candidate_margins_pixels(:)';
    else,margins=[];end
    for margin=margins
        box=[max(1,core(1)-margin),min(size(C,1),core(2)+margin), ...
             max(1,core(3)-margin),min(size(C,2),core(4)+margin)];
        sy=box(1):box(2);sx=box(3):box(4);
        trial=struct('margin',margin,'valid_overlap',all(C(sy,sx),'all'), ...
            'core_ssim',NaN,'core_fold_fraction',NaN,'transition_gradient_p95',NaN,'accepted',false, ...
            'protected_conflict',protect&&any(protected(sy,sx),'all'), ...
            'seam_checked',false,'seam_before',currentq,'seam_after',NaN,'seam_rejected',false);
        if trial.valid_overlap && ~trial.protected_conflict
            [u,v,stat,f]=realign_context_boundary(img1,img2,box,As2(sy,sx),false,'ownership');
            cy=iy-box(1)+1;cx=ix-box(3)+1;
            trial.core_ssim=1-mean(evalQualityofSeam(u(cy,cx,:),v(cy,cx,:),C(iy,ix),pp,21));
            trial.core_fold_fraction=mean(f.jacobian(cy,cx)<=0,'all');
            ring=true(numel(sy),numel(sx));ring(cy,cx)=false;
            trial.transition_gradient_p95=p95(f.gradient_norm(ring));
            quality=isfinite(trial.core_ssim)&&trial.core_ssim>=baseq-cfg.core_ssim_tolerance;
            geometry=trial.core_fold_fraction<=basefold+1e-12 && trial.transition_gradient_p95<=basegrad+1e-12;
            if strcmp(mode,'fixed'),accept=true;
            elseif strcmp(mode,'adaptive_no_geometry'),accept=quality;
            else,accept=quality&&geometry;end
            if accept
                [ca,cb]=patchSeamEstimation(u,v,As2(sy,sx),Bs2(sy,sx));
                edge=false(size(ca));edge([1,end],:)=true;edge(:,[1,end])=true;
                % Check perimeter labels explicitly; support is wholly valid.
                olda=As2(sy,sx);oldb=Bs2(sy,sx);
                assert(isequal(ca(edge),olda(edge))&&isequal(cb(edge),oldb(edge)),'Boundary label change');
                assert(stat.max_owned_perimeter_displacement<1e-12,'Owned boundary moved');
                if checkseam
                    q=panorama_ssim(img1,img2,As2,Bs2,box,u,v,ca,cb);
                    trial.seam_checked=true;trial.seam_after=q;
                    accept=isfinite(q)&&q>=currentq-1e-12;
                    trial.seam_rejected=~accept;
                else,q=NaN;end
                if accept
                    chosen=box;w1=u;w2=v;aa=ca;ab=cb;chosenmargin=margin;trial.accepted=true;chosenq=q;
                end
            end
        end
        trials=[trials,trial]; %#ok<AGROW>
        if trial.accepted,break;end
    end
    sy=chosen(1):chosen(2);sx=chosen(3):chosen(4);
    overlap=nnz(touched(sy,sx));qbefore=currentq;
    if protect&&any(protected(sy,sx),'all'),skip=true;skipreason='protected_fallback_conflict';end
    if checkseam&&~skip&&isnan(chosenq)
        chosenq=panorama_ssim(img1,img2,As2,Bs2,chosen,w1,w2,aa,ab);
        if ~isfinite(chosenq)||chosenq<currentq-1e-12,skip=true;skipreason='fallback_seam_regression';end
    end
    if ~skip
        img1(sy,sx,:)=w1;img2(sy,sx,:)=w2;As2(sy,sx)=aa;Bs2(sy,sx)=ab;
        touched(sy,sx)=true;
        if checkseam,currentq=chosenq;end
        % Protect committed support plus the 21x21 scorer's 10-pixel halo.
        hy=max(1,chosen(1)-10):min(size(C,1),chosen(2)+10);
        hx=max(1,chosen(3)-10):min(size(C,2),chosen(4)+10);
        protected(hy,hx)=true;
    end
    row=struct('core',core,'support',chosen,'selected_margin',chosenmargin, ...
        'risk',risk,'base_core_ssim',baseq,'base_fold_fraction',basefold, ...
        'base_gradient_p95',basegrad,'preceding_support_overlap_pixels',overlap,'trials',trials, ...
        'skipped',skip,'skip_reason',skipreason,'global_seam_before',qbefore,'global_seam_after',currentq);
    log=[log,row]; %#ok<AGROW>
end
function q=panorama_ssim(x,y,a,b,r,u,v,ca,cb)
iy=r(1):r(2);ix=r(3):r(4);x(iy,ix,:)=u;y(iy,ix,:)=v;a(iy,ix)=ca;b(iy,ix)=cb;
q=panorama_seam_ssim_fast(x,y,a,b);
end
end
function v=p95(x)
x=sort(x(:));if isempty(x),v=0;else,v=x(max(1,ceil(.95*numel(x))));end
end
