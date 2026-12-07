function [a,b,x,y,log,geo]=geometry_visibility_lpam(x,y,initA,initB,lambda,cfg)
% Visibility/topology factorial study; frozen legacy selector remains unchanged.
a=initA;b=initB;log=struct([]);A=imfill(rgb2gray(x)>0,'holes');C=A&imfill(rgb2gray(y)>0,'holes');
[mapx,mapy]=meshgrid(1:size(x,2),1:size(x,1));support=false(size(a));
[yy,xx]=find(imdilate(initA,strel('diamond',1))&A&initB);
[err,boxes]=evalQualityofSeam(x,y,C,[yy,xx],21);
marked=false(size(C));n=0;L=zeros(size(C));
if ~isempty(err)&&max(err)>1.5*mean(err)
    boxes=boxes(err>=graythresh(err),:);
    for k=1:size(boxes,1),r=boxes(k,:);marked(r(1):r(2),r(3):r(4))=true;end
    [L,n]=bwlabel(imclose(marked,strel('square',10)));
end
current=panorama_seam_ssim_fast(x,y,a,b);validsource=imerode(A,strel('diamond',1));
for k=1:n
    [ys,xs]=find(L==k);core=[min(ys),max(ys),min(xs),max(xs)];
    % Add a one-pixel derivative halo outside the fixed evaluation domain.
    dr=[max(2,core(1)-cfg.domain_margin),min(size(A,1)-1,core(2)+cfg.domain_margin),max(2,core(3)-cfg.domain_margin),min(size(A,2)-1,core(4)+cfg.domain_margin)];
    ry=(dr(1)-1):(dr(2)+1);rx=(dr(3)-1):(dr(4)+1);
    maskdomain=validsource(ry,rx);maskdomain([1,end],:)=false;maskdomain(:,[1,end])=false;
    assert(any(maskdomain,'all'),'Empty geometry domain');
    incomingx=mapx(ry,rx);incomingy=mapy(ry,rx);risk0=geometry_map_diagnostics(incomingx,incomingy,cfg);
    qbefore=current;bestq=current;bestutility=0;selected=-1;chosen=core;trials=struct([]);chosenrisk=0;
    for margin=cfg.margins(:)'
        r=[max(1,core(1)-margin),min(size(C,1),core(2)+margin),max(1,core(3)-margin),min(size(C,2),core(4)+margin)];iy=r(1):r(2);ix=r(3):r(4);
        valid=margin==0||all(C(iy,ix),'all');
        t=struct('margin',margin,'valid',valid,'seam_ssim',NaN,'added_geometry_cost',NaN,'utility',NaN,'new_negative_pixels',NaN,'new_scale_pixels',NaN,'visible_negative_before',NaN,'visible_negative_after',NaN,'newly_exposed_negative_pixels',NaN,'visible_added_cost',NaN,'hidden_added_cost',NaN);
        if valid
            if margin==0,mask=initA(iy,ix);maskb=initB(iy,ix);taper=false;else,mask=a(iy,ix);maskb=b(iy,ix);taper='ownership';end
            [p,q,stat,f]=realign_context_boundary(x,y,r,mask,false,taper);[ma,mb]=patchSeamEstimation(p,q,mask,maskb);
            assert(all(isfinite(p),'all')&&~any(ma&mb,'all'),'Invalid candidate');
            if margin>0
                edge=false(size(ma));edge([1,end],:)=true;edge(:,[1,end])=true;
                assert(all(ma(edge)==mask(edge))&&all(mb(edge)==maskb(edge))&&stat.max_owned_perimeter_displacement<1e-12,'Invalid perimeter');
            end
            [gx,gy]=meshgrid(1:numel(ix),1:numel(iy));sx=min(max(gx+f.ux,1),numel(ix));sy=min(max(gy+f.uy,1),numel(iy));
            nx=interp2(mapx(iy,ix),sx,sy,'bicubic');ny=interp2(mapy(iy,ix),sx,sy,'bicubic');
            tx=incomingx;ty=incomingy;ly=iy-ry(1)+1;lx=ix-rx(1)+1;tx(ly,lx)=nx;ty(ly,lx)=ny;
            [risk,J,sm,sn]=geometry_map_diagnostics(tx,ty,cfg);[~,J0,sm0,sn0]=geometry_map_diagnostics(incomingx,incomingy,cfg);
            candidateA=a(ry,rx);candidateA(ly,lx)=ma;
            visible0=a(ry,rx)&maskdomain;visible1=candidateA&maskdomain;
            topo=(J < -cfg.determinant_epsilon)|(abs(J)<=cfg.determinant_epsilon);
            topo0=(J0 < -cfg.determinant_epsilon)|(abs(J0)<=cfg.determinant_epsilon);
            if strcmp(cfg.penalty_mode,'legacy')
                inc=max(0,risk-risk0);added=mean(inc(maskdomain));
            else
                sc=risk-cfg.topology_cost*topo;sc0=risk0-cfg.topology_cost*topo0;
                rc=sc+cfg.selected_topology_cost*topo;rb=sc0+cfg.selected_topology_cost*topo0;
                inc=max(0,rc-rb);
                if cfg.exposure_cost
                    exposed=visible1&~visible0;inc(exposed)=max(inc(exposed),rc(exposed));
                end
                weights=cfg.hidden_weight+(1-cfg.hidden_weight)*(visible0|visible1);
                inc=inc.*weights;added=mean(inc(maskdomain));
            end
            t.visible_negative_before=nnz(visible0&(J0 < -cfg.determinant_epsilon));
            t.visible_negative_after=nnz(visible1&(J < -cfg.determinant_epsilon));
            t.newly_exposed_negative_pixels=nnz(visible1&~visible0&(J < -cfg.determinant_epsilon));
            t.visible_added_cost=sum(inc(maskdomain&(visible0|visible1)))/nnz(maskdomain);
            t.hidden_added_cost=sum(inc(maskdomain&~(visible0|visible1)))/nnz(maskdomain);
            t.added_geometry_cost=added;t.new_negative_pixels=nnz(maskdomain&(J < -cfg.determinant_epsilon)&~(J0 < -cfg.determinant_epsilon));
            t.new_scale_pixels=nnz(maskdomain&((sm>2)|(sn<.5))&~((sm0>2)|(sn0<.5)));
            X=x;Y=y;AA=a;BB=b;X(iy,ix,:)=p;Y(iy,ix,:)=q;AA(iy,ix)=ma;BB(iy,ix)=mb;
            s=panorama_seam_ssim_fast(X,Y,AA,BB);utility=s-qbefore-lambda*added;t.seam_ssim=s;t.utility=utility;
            accept=isfinite(s)&&s>=qbefore-1e-12&&((margin==0&&utility>=bestutility-1e-12)||(margin>0&&utility>bestutility+1e-12));
            if accept
                bestutility=utility;bestq=s;selected=margin;chosen=r;u=p;v=q;ca=ma;cb=mb;chosenx=nx;choseny=ny;chosenrisk=added;
            end
        end
        trials=[trials,t]; %#ok<AGROW>
    end
    if selected>=0
        iy=chosen(1):chosen(2);ix=chosen(3):chosen(4);x(iy,ix,:)=u;y(iy,ix,:)=v;a(iy,ix)=ca;b(iy,ix)=cb;
        mapx(iy,ix)=chosenx;mapy(iy,ix)=choseny;support(iy,ix)=true;current=bestq;
    end
    assert(current>=qbefore-1e-12&&bestutility>=-1e-12,'Selection regression');
    log=[log,struct('core',core,'support',chosen,'selected_margin',selected,'seam_before',qbefore,'seam_after',current,'added_geometry_cost',chosenrisk,'utility',bestutility,'domain',dr,'domain_pixels',nnz(maskdomain),'trials',trials)]; %#ok<AGROW>
end
[risk,J,sm,sn]=geometry_map_diagnostics(mapx,mapy,cfg);
geo=struct('jdet',single(J),'smax',single(sm),'smin',single(sn),'risk',single(risk),'support',support,'sourcevalid',validsource);
end
