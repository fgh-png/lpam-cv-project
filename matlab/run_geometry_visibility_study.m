function run_geometry_visibility_study(ids,name,inputmanifest)
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
basecfg=jsondecode(fileread(fullfile(root,'configs','geometry_selection_v1.json')));study=jsondecode(fileread(fullfile(root,'configs','geometry_visibility_v2.json')));
if nargin<1,ids=[9,20,1:8,10:19];end
if nargin<2,name='geometry_visibility_full20_v2';end
external=nargin>=3;
if external,manifest=jsondecode(fileread(fullfile(root,inputmanifest)));end
out=fullfile(root,'results',name);if ~isfolder(out),mkdir(out);end
files={'matlab/geometry_visibility_lpam.m','matlab/geometry_map_diagnostics.m','configs/geometry_selection_v1.json','configs/geometry_visibility_v2.json','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m'};
provenance=struct;for f=1:numel(files),provenance.(sprintf('file%d',f))=struct('path',files{f},'sha256',sha256_file(fullfile(root,files{f})));end
for id=ids
    dest=fullfile(out,sprintf('pair%d',id));if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    if external
        item=manifest.selected(id);paths=cellfun(@(p)fullfile(root,p),item.inputs,'UniformOutput',false);
        for q=1:2,assert(strcmp(sha256_file(paths{q}),item.images(q).sha256),'Input hash changed');end
        bname=sprintf('visibility_fresh_pair%d_native',id);
        if ~isfile(fullfile(root,'results',bname,'run.json')),run_baseline(num2str(id),0,bname,'vlfeat_paper',paths);end
    else,bname=sprintf('paper_vlfeat_pair%d_native',id);end
    d=load(fullfile(root,'results',bname,'intermediates.mat'));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');[yy,xx]=find(imdilate(d.a0,strel('diamond',1))&d.b0&imfill(rgb2gray(d.warp1)>0,'holes'));
    row=struct('pair',id,'status','running','study',study,'provenance',provenance,'lpam_metrics',d.score1,'initial_metrics',d.score0,'groups',struct([]));
    if external,row.source=item.source;else,row.source=sprintf('development%d',id);end
    for k=1:numel(study.groups)
        group=study.groups(k);cfg=basecfg;fields=fieldnames(group);for q=1:numel(fields),cfg.(fields{q})=group.(fields{q});end
        timer=tic;[a,b,x,y,regions,g]=geometry_visibility_lpam(d.warp1,d.warp2,d.a0,d.b0,study.lambda,cfg);secs=toc(timer);
        [~,metrics]=panorama_seam_ssim_fast(x,y,a,b);img=im2uint8(min(max(x.*a+y.*b,0),1));parity=false;
        if strcmp(group.label,'legacy')&&~external
            prev=fullfile(root,'results','geometry_selection_full20_v1',sprintf('pair%d',id));r=jsondecode(fileread(fullfile(prev,'run.json')));
            assert(max(abs(metrics(:)-r.groups(2).metrics(:)))<1e-10&&isequal(img,imread(fullfile(prev,'lambda_0p1.png'))),'Legacy parity failure');
            assert(isequal(a,logical(imread(fullfile(prev,'lambda_0p1_a.png'))))&&isequal(b,logical(imread(fullfile(prev,'lambda_0p1_b.png')))),'Legacy mask mismatch');parity=true;
        end
        assert(all(isfinite(x),'all')&&~any(a&b,'all'),'Invalid output');
        jdet=g.jdet;smax=g.smax;smin=g.smin;support=g.support;sourcevalid=g.sourcevalid;
        save(fullfile(dest,[group.label '.mat']),'a','b','jdet','smax','smin','support','sourcevalid','-v7');
        imwrite(img,fullfile(dest,[group.label '.png']));imwrite(a,fullfile(dest,[group.label '_a.png']));imwrite(b,fullfile(dest,[group.label '_b.png']));
        row.groups=[row.groups,struct('label',group.label,'metrics',metrics,'fixed_initial_seam_ssim',panorama_seam_ssim_fast(x,y,a,b,C,[yy,xx]),'regions',regions,'seconds',secs,'legacy_parity_passed',parity,'lost_coverage',nnz((d.a0|d.b0)&~(a|b)))]; %#ok<AGROW>
        fprintf('VISIBILITY %s %s %s COMPLETE SSIM %.8f\n',name,row.source,group.label,metrics(3));
    end
    if external
        [a,b,x,y,regions,g]=geometry_selection_lpam(d.warp1,d.warp2,d.a0,d.b0,0,basecfg);
        [~,metrics]=panorama_seam_ssim_fast(x,y,a,b);row.seam_only_metrics=metrics;
        row.seam_only_fixed_ssim=panorama_seam_ssim_fast(x,y,a,b,C,[yy,xx]);row.seam_only_regions=regions;
        jdet=g.jdet;smax=g.smax;smin=g.smin;support=g.support;sourcevalid=g.sourcevalid;
        save(fullfile(dest,'seam_only.mat'),'a','b','jdet','smax','smin','support','sourcevalid','-v7');
        imwrite(min(max(x.*a+y.*b,0),1),fullfile(dest,'seam_only.png'));
    end
    row.status='completed';fid=fopen(fullfile(dest,'run.json'),'w');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
end
disp('VISIBILITY STUDY COMPLETE');
end
