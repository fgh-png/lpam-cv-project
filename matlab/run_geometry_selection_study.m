function run_geometry_selection_study(ids,weights,name)
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg=jsondecode(fileread(fullfile(root,'configs','geometry_selection_v1.json')));
if nargin<1,ids=cfg.pilot_ids(:)';end
if nargin<2,weights=cfg.pilot_weights(:)';end
if nargin<3,name='geometry_selection_pilot_v1';end
out=fullfile(root,'results',name);if ~isfolder(out),mkdir(out);end
files={'matlab/geometry_selection_lpam.m','matlab/geometry_map_diagnostics.m','configs/geometry_selection_v1.json'};
provenance=struct;for f=1:numel(files),provenance.(sprintf('file%d',f))=struct('path',files{f},'sha256',sha256_file(fullfile(root,files{f})));end
for id=ids
    dest=fullfile(out,sprintf('pair%d',id));if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    old=fullfile(root,'results','aggressive_expansion_v1',sprintf('pair%d',id));prev=jsondecode(fileread(fullfile(old,'run.json')));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
    [yy,xx]=find(imdilate(d.a0,strel('diamond',1))&d.b0&imfill(rgb2gray(d.warp1)>0,'holes'));
    row=struct('pair',id,'status','running','config',cfg,'provenance',provenance,'lpam_metrics',d.score1,'gate_metrics',prev.best0.metrics,'groups',struct([]));
    for weight=weights
        label=strrep(sprintf('lambda_%g',weight),'.','p');timer=tic;
        [a,b,x,y,regions,g]=geometry_selection_lpam(d.warp1,d.warp2,d.a0,d.b0,weight,cfg);secs=toc(timer);
        [~,metrics]=panorama_seam_ssim_fast(x,y,a,b);img=im2uint8(min(max(x.*a+y.*b,0),1));
        assert(all(isfinite(x),'all')&&~any(a&b,'all'),'Invalid output');
        parity=false;
        if weight==0
            assert(max(abs(metrics(:)-prev.best64.metrics(:)))<1e-10&&isequal(img,imread(fullfile(old,'best64.png'))),'Zero-weight reference mismatch');
            assert(isequal(a,logical(imread(fullfile(old,'best64_a.png'))))&&isequal(b,logical(imread(fullfile(old,'best64_b.png')))),'Zero-weight masks mismatch');parity=true;
        end
        jdet=g.jdet;smax=g.smax;smin=g.smin;risk=g.risk;support=g.support;sourcevalid=g.sourcevalid;
        save(fullfile(dest,[label '.mat']),'a','b','jdet','smax','smin','risk','support','sourcevalid','-v7');
        row.groups=[row.groups,struct('lambda',weight,'label',label,'metrics',metrics,'fixed_initial_seam_ssim',panorama_seam_ssim_fast(x,y,a,b,C,[yy,xx]), ...
            'seconds_with_geometry',secs,'regions',regions,'zero_weight_parity_passed',parity,'added_coverage',nnz((a|b)&~(d.a0|d.b0)),'lost_coverage',nnz((d.a0|d.b0)&~(a|b)))]; %#ok<AGROW>
        imwrite(img,fullfile(dest,[label '.png']));imwrite(a,fullfile(dest,[label '_a.png']));imwrite(b,fullfile(dest,[label '_b.png']));
        fprintf('GEOMETRY %s pair%d %s COMPLETE SSIM %.8f\n',name,id,label,metrics(3));
    end
    row.status='completed';fid=fopen(fullfile(dest,'run.json'),'w');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
end
disp('GEOMETRY SELECTION STUDY COMPLETE');
end
