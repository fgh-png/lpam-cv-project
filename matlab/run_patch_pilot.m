function run_patch_pilot()
% Exploratory regional pilot, NOT full-panorama or held-out evaluation.
root=fileparts(fileparts(mfilename('fullpath')));repo=fullfile(root,'third_party','LPAM_seam-cutting-main');addpath(genpath(repo));
out=fullfile(root,'results','context_boundary_pilot_v1');assert(~isfolder(out),'Refusing overwrite');mkdir(out);
rows=struct([]);
for id=[1,10,18]
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    A=imfill(imbinarize(rgb2gray(d.warp1),0),'holes');B=imfill(imbinarize(rgb2gray(d.warp2),0),'holes');
    [ys,xs]=find(imdilate(d.a0,strel('diamond',1))&A&d.b0);
    [err,boxes]=evalQualityofSeam(d.warp1,d.warp2,A&B,[ys,xs],21);
    marked=false(size(A));boxes=boxes(err>=graythresh(err),:);
    for k=1:size(boxes,1),r=boxes(k,:);marked(r(1):r(2),r(3):r(4))=true;end
    [L,n]=bwlabel(imclose(marked,strel('square',10)));regions=zeros(n,4);
    for k=1:n,[y,x]=find(L==k);regions(k,:)=[min(y),max(y),min(x),max(x)];end
    assert(n>0,'No extracted region');[~,k]=max((regions(:,2)-regions(:,1)+1).*(regions(:,4)-regions(:,3)+1));
    box=regions(k,:);iy=box(1):box(2);ix=box(3):box(4);mask=d.a0(iy,ix);maskb=d.b0(iy,ix);
    modes={'original','context','taper','both'};
    for m=1:4
        timer=tic;[w1,w2,s]=realign_context_boundary(d.warp1,d.warp2,box,mask,ismember(m,[2,4]),ismember(m,[3,4]));
        if m==1
            [u1,u2]=realignmentviaSIFTflow(d.warp1(iy,ix,:),d.warp2(iy,ix,:),mask);
            assert(max(abs(w1-u1),[],'all')<1e-10 && isequal(w2,u2),'Original flow parity failed');
        end
        if ismember(m,[3,4])
            assert(s.max_perimeter_displacement<1e-12 && s.max_perimeter_rgb_change<1e-10,'Boundary identity failed');
        end
        [a,b]=patchSeamEstimation(w1,w2,mask,maskb);[img,score]=seamBlending(w1,w2,a,b);
        s.pair=id;s.mode=modes{m};s.box=box;s.patch_metrics=score;s.seconds_including_score=toc(timer);
        rows=[rows,s]; %#ok<AGROW>
        imwrite(min(max(img,0),1),fullfile(out,sprintf('pair%d_%s.png',id,modes{m})));
        fprintf('PATCH PILOT %d %s\n',id,modes{m});
    end
end
fid=fopen(fullfile(out,'pilot.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
end
