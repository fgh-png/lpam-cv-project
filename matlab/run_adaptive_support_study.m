function run_adaptive_support_study(ids,study,input_prefix)
if nargin<1,ids=[1,10,18];end
if nargin<2,study='adaptive_support_development_v1';end
if nargin<3,input_prefix='paper_vlfeat';end
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg=jsondecode(fileread(fullfile(root,'configs','adaptive_support_v1.json')));
out=fullfile(root,'results',study);if ~isfolder(out),mkdir(out);end
for id=ids
    dest=fullfile(out,sprintf('pair%d',id));
    if isfile(fullfile(dest,'run.json')),continue;end
    if ~isfolder(dest),mkdir(dest);end
    d=load(fullfile(root,'results',sprintf('%s_pair%d_native',input_prefix,id),'intermediates.mat'));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
    [yy,xx]=find(imdilate(d.a0,strel('diamond',1)) & d.b0 & imfill(rgb2gray(d.warp1)>0,'holes'));
    row=struct('pair',id,'config',cfg,'initial_metrics',d.score0,'reference_metrics',d.score1);
    for mode={'original','fixed','adaptive','adaptive_no_geometry'}
        name=mode{1};rng(0);timer=tic;
        [a,b,w1,w2,regions]=adaptive_support_lpam(d.warp1,d.warp2,d.a0,d.b0,name,cfg);
        seconds=toc(timer);
        if strcmp(name,'original')
            delta=max([max(abs(w1-d.corrected1),[],'all'),max(abs(w2-d.corrected2),[],'all')]);
            assert(delta<1e-10&&isequal(a,d.a1)&&isequal(b,d.b1),'Full panorama reference mismatch');
            row.parity_max_error=delta;
        end
        assert(~any(a&b,'all')&&all(isfinite(w1),'all'),'Invalid masks or pixels');
        [img,score]=seamBlending(w1,w2,a,b);
        fixed=1-mean(evalQualityofSeam(w1,w2,C,[yy,xx],21));
        expanded=0;if ~isempty(regions),expanded=sum([regions.selected_margin]>0);end
        s=struct('metrics',score,'fixed_original_seam_ssim',fixed,'regions',regions, ...
            'seconds_including_selection_diagnostics',seconds, ...
            'extra_coverage_pixels',nnz((a|b)&~(d.a0|d.b0)), ...
            'lost_coverage_pixels',nnz((d.a0|d.b0)&~(a|b)), ...
            'expanded_regions',expanded,'region_count',numel(regions));
        row.(name)=s;
        imwrite(min(max(img,0),1),fullfile(dest,[name '.png']));
        imwrite(a,fullfile(dest,[name '_a.png']));imwrite(b,fullfile(dest,[name '_b.png']));
    end
    row.status='completed';
    fid=fopen(fullfile(dest,'run.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
    fprintf('ADAPTIVE FULL PANORAMA %d COMPLETE\n',id);
end
end
