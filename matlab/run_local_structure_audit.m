function run_local_structure_audit()
% Diagnostic-only export; never changes the frozen decision rule.
root=fileparts(fileparts(mfilename('fullpath')));
addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
out=fullfile(root,'results','local_structure_v1');if ~isfolder(out),mkdir(out);end
frozen=jsondecode(fileread(fullfile(root,'configs','aggressive_independent_frozen_v1.json')));
keys={'configs/aggressive_expansion_v1.json','matlab/aggressive_expansion_lpam.m','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m'};
hashes=struct2cell(frozen.code_sha256);
for k=1:numel(keys),assert(strcmp(sha256_file(fullfile(root,keys{k})),hashes{k}),'Frozen bytes changed');end
cfg=frozen.algorithm_config;
src=fileread(fullfile(root,'matlab','aggressive_expansion_lpam.m'));
src=strrep(src,'=aggressive_expansion_lpam(', '=aggressive_expansion_diagnostic(');
anchor='geometry=struct(''map_fold_fraction'',fold,''map_displacement_p95'',p95,''evaluated_pixels'',N);';
assert(count(src,anchor)==1);
extra=[' geometry.mapx=mapx;geometry.mapy=mapy;'];
src=strrep(src,anchor,[anchor extra]);
fid=fopen(fullfile(out,'aggressive_expansion_diagnostic.m'),'w');fprintf(fid,'%s',src);fclose(fid);addpath(out);
modes={'fixed0','best0','best32','best64'};
for c=1:6
    if c<=5
        name=sprintf('independent_%d',c);base=fullfile(root,'results',sprintf('independent_parallax_pair%d_native',c));
        previous=fullfile(root,'results','aggressive_independent_v1',sprintf('pair%d',c));
    else
        name='development_20';base=fullfile(root,'results','paper_vlfeat_pair20_native');
        previous=fullfile(root,'results','aggressive_expansion_v1','pair20');
    end
    dest=fullfile(out,name);if ~isfolder(dest),mkdir(dest);end
    d=load(fullfile(base,'intermediates.mat'));support=false(size(d.a0));common=true(size(d.a0));records=struct;
    for k=1:numel(modes)
        mode=modes{k};[a,b,x,y,regions,g]=aggressive_expansion_diagnostic(d.warp1,d.warp2,d.a0,d.b0,mode,cfg);
        assert(isfield(g,'mapx'),'No map exported');
        if strcmp(mode,'fixed0')
            assert(isequal(a,d.a1)&&isequal(b,d.b1)&&max(abs(x-d.corrected1),[],'all')<1e-10&&max(abs(y-d.corrected2),[],'all')<1e-10,'Reference mismatch');
            expected=imread(fullfile(base,'lpam_corrected_frames.png'));
        else
            expected=imread(fullfile(previous,[mode '.png']));
            assert(isequal(a,logical(imread(fullfile(previous,[mode '_a.png']))))&&isequal(b,logical(imread(fullfile(previous,[mode '_b.png'])))),'Mask mismatch');
        end
        assert(isequal(im2uint8(min(max(x.*a+y.*b,0),1)),expected),'Image mismatch');
        [xx,xy]=gradient(g.mapx);[yx,yy]=gradient(g.mapy);detj=xx.*yy-xy.*yx;
        f2=xx.^2+xy.^2+yx.^2+yy.^2;disc=sqrt(max(0,f2.^2-4*detj.^2));
        smax=single(sqrt(max(0,(f2+disc)/2)));smin=single(sqrt(max(0,(f2-disc)/2)));jdet=single(detj);
        [ox,oy]=meshgrid(1:size(a,2),1:size(a,1));displacement=single(hypot(g.mapx-ox,g.mapy-oy));
        save(fullfile(dest,[mode '.mat']),'a','b','jdet','smax','smin','displacement','regions','-v7');
        common=common&a;
        for t=1:numel(regions)
            if regions(t).selected_margin>=0,r=regions(t).support;support(r(1):r(2),r(3):r(4))=true;end
        end
        records.(mode)=struct('parity_passed',true,'regions',regions);
        fprintf('STRUCTURE %s %s PARITY PASS\n',name,mode);
        clear g x y xx xy yx yy ox oy
    end
    sourcevalid=imfill(rgb2gray(d.warp1)>0,'holes');
    initial_domain=imerode(sourcevalid,strel('diamond',1))&support;
    common_domain=imerode(common,strel('diamond',1))&initial_domain;
    save(fullfile(dest,'domains.mat'),'support','initial_domain','common_domain','-v7');
    fid=fopen(fullfile(dest,'audit.json'),'w');fprintf(fid,'%s',jsonencode(records));fclose(fid);
end
disp('LOCAL STRUCTURE EXPORT COMPLETE');
end
