function run_original_geometry_reference()
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
cfg=jsondecode(fileread(fullfile(root,'configs','aggressive_expansion_v1.json')));rows=struct([]);
for id=1:5
    record=fullfile(root,'results',sprintf('independent_parallax_pair%d_native',id),'intermediates.mat');
    if ~isfile(record),continue;end
    d=load(record);
    % fixed0 is a single forced original-size candidate (evaluated twice,
    % from the same state); observer only, not a new decision policy.
    [a,b,x,y,~,g]=aggressive_expansion_lpam(d.warp1,d.warp2,d.a0,d.b0,'fixed0',cfg);
    assert(isequal(a,d.a1)&&isequal(b,d.b1)&&max(abs(x-d.corrected1),[],'all')<1e-10&&max(abs(y-d.corrected2),[],'all')<1e-10,'Original reference geometry parity failed');
    rows=[rows,struct('pair',id,'geometry',g,'parity_passed',true)]; %#ok<AGROW>
end
fid=fopen(fullfile(root,'analysis','original_independent_geometry.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
disp('ORIGINAL GEOMETRY REFERENCE VERIFIED');
end
