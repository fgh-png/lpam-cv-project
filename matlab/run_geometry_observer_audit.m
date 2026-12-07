function run_geometry_observer_audit()
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg=jsondecode(fileread(fullfile(root,'configs','aggressive_expansion_v1.json')));rows=struct([]);
for id=[4,20,6]
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    for mode={'best0','fixed64','best64'}
        m=mode{1};[a,b,x,y,~,g]=aggressive_expansion_lpam(d.warp1,d.warp2,d.a0,d.b0,m,cfg);
        old=fullfile(root,'results','aggressive_expansion_v1',sprintf('pair%d',id));
        img=x.*a+y.*b;assert(isequal(im2uint8(min(max(img,0),1)),imread(fullfile(old,[m '.png']))),'Observer changed image');
        assert(isequal(a,logical(imread(fullfile(old,[m '_a.png']))))&&isequal(b,logical(imread(fullfile(old,[m '_b.png'])))),'Observer changed masks');
        rows=[rows,struct('pair',id,'mode',m,'geometry',g,'parity_passed',true)]; %#ok<AGROW>
    end
end
fid=fopen(fullfile(root,'analysis','geometry_observer_audit.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
disp('GEOMETRY OBSERVER PARITY VERIFIED');
end
