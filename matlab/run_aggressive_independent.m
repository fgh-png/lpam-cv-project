function run_aggressive_independent()
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
frozen=jsondecode(fileread(fullfile(root,'configs','aggressive_independent_frozen_v1.json')));
cfg=jsondecode(fileread(fullfile(root,'configs','aggressive_expansion_v1.json')));assert(isequal(cfg,frozen.algorithm_config),'Frozen config changed');
% jsondecode transforms path keys, so verify using the exact known path list.
keys={'configs/aggressive_expansion_v1.json','matlab/aggressive_expansion_lpam.m','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m'};
hashes=struct2cell(frozen.code_sha256);
for k=1:numel(keys),assert(strcmp(sha256_file(fullfile(root,keys{k})),hashes{k}),'Frozen algorithm bytes changed');end
manifest=jsondecode(fileread(fullfile(root,'analysis','independent_input_manifest_frozen.json')));assert(strcmp(manifest.status,'input_review_complete'));
out=fullfile(root,'results','aggressive_independent_v1');if ~isfolder(out),mkdir(out);end
for i=1:numel(manifest.selected)
    input=manifest.selected(i);id=input.id;dest=fullfile(out,sprintf('pair%d',id));
    if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    row=struct('pair',id,'source',input.source,'status','running','config',cfg);
    try
        paths=cellfun(@(p)fullfile(root,p),input.inputs,'UniformOutput',false);
        for k=1:2,assert(strcmp(sha256_file(paths{k}),input.images(k).sha256),'Input hash changed');end
        name=sprintf('independent_parallax_pair%d_native',id);record=fullfile(root,'results',name,'run.json');
        if ~isfile(record),run_baseline(num2str(id),0,name,'vlfeat_paper',paths);end
        base=jsondecode(fileread(record));assert(strcmp(base.status,'completed'),'External reference failed');
        d=load(fullfile(root,'results',name,'intermediates.mat'));
        row.lpam_metrics=d.score1;row.initial_metrics=d.score0;
        C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
        [yy,xx]=find(imdilate(d.a0,strel('diamond',1))&d.b0&imfill(rgb2gray(d.warp1)>0,'holes'));
        row.lpam_fixed_seam_ssim=panorama_seam_ssim_fast(d.corrected1,d.corrected2,d.a1,d.b1,C,[yy,xx]);
        for j=1:numel(cfg.groups)
            mode=cfg.groups{j};timer=tic;
            [a,b,x,y,regions,g]=aggressive_expansion_lpam(d.warp1,d.warp2,d.a0,d.b0,mode,cfg);
            secs=toc(timer);[~,metrics]=panorama_seam_ssim_fast(x,y,a,b);img=x.*a+y.*b;
            assert(all(isfinite(img),'all')&&~any(a&b,'all'),'Invalid output');
            if strcmp(mode,'best0')
                oldcfg=jsondecode(fileread(fullfile(root,'configs','adaptive_support_v1.json')));
                oldcfg.candidate_margins_pixels=[];oldcfg.protect_previous=false;oldcfg.check_final_seam=true;
                [ra,rb,rx,ry]=adaptive_support_lpam(d.warp1,d.warp2,d.a0,d.b0,'adaptive',oldcfg);
                assert(isequal(a,ra)&&isequal(b,rb)&&max(abs(x-rx),[],'all')<1e-10&&max(abs(y-ry),[],'all')<1e-10,'Gate reference mismatch');
            elseif strcmp(mode,'fixed16')
                oldcfg=jsondecode(fileread(fullfile(root,'configs','adaptive_support_v1.json')));
                [ra,rb,rx,ry]=adaptive_support_lpam(d.warp1,d.warp2,d.a0,d.b0,'fixed',oldcfg);
                assert(isequal(a,ra)&&isequal(b,rb)&&max(abs(x-rx),[],'all')<1e-10&&max(abs(y-ry),[],'all')<1e-10,'Fixed reference mismatch');
            end
            row.(mode)=struct('metrics',metrics,'fixed_initial_seam_ssim',panorama_seam_ssim_fast(x,y,a,b,C,[yy,xx]), ...
                'seconds_with_geometry_observer',secs,'regions',regions,'geometry',g, ...
                'added_coverage',nnz((a|b)&~(d.a0|d.b0)),'lost_coverage',nnz((d.a0|d.b0)&~(a|b)));
            imwrite(min(max(img,0),1),fullfile(dest,[mode '.png']));imwrite(a,fullfile(dest,[mode '_a.png']));imwrite(b,fullfile(dest,[mode '_b.png']));
            fprintf('INDEPENDENT %s %s COMPLETE\n',input.source,mode);
        end
        row.status='completed';
    catch err
        row.status='failed';row.error=struct('identifier',err.identifier,'message',err.message);fprintf(2,'INDEPENDENT %s FAILED: %s\n',input.source,err.message);
    end
    fid=fopen(fullfile(dest,'run.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
end
end
