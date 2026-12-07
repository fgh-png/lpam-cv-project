function audit_support_feasibility()
root=fileparts(fileparts(mfilename('fullpath')));rows=struct([]);
for id=1:5
    r=jsondecode(fileread(fullfile(root,'results','geometry_visibility_fresh_v2',sprintf('pair%d',id),'run.json')));
    if ~strcmp(r.status,'completed'),continue;end
    d=load(fullfile(root,'results',sprintf('visibility_fresh_pair%d_native',id),'intermediates.mat'));
    C=imfill(rgb2gray(d.warp1)>0,'holes')&imfill(rgb2gray(d.warp2)>0,'holes');
    regions=r.groups(1).regions;
    for k=1:numel(regions)
        core=regions(k).core(:)';iy=core(1):core(2);ix=core(3):core(4);trials=struct([]);
        for margin=[8,16,32,64]
            dirs=[1,1,1,1;1,0,0,0;0,1,0,0;0,0,1,0;0,0,0,1];
            for j=1:size(dirs,1)
                e=dirs(j,:)*margin;box=[max(1,core(1)-e(1)),min(size(C,1),core(2)+e(2)),max(1,core(3)-e(3)),min(size(C,2),core(4)+e(4))];
                valid=all(C(box(1):box(2),box(3):box(4)),'all');
                trials=[trials,struct('margin',margin,'direction',j,'valid',valid)]; %#ok<AGROW>
            end
        end
        rows=[rows,struct('source',r.source,'region',k,'core',core,'core_pixels',numel(C(iy,ix)),'core_outside_overlap',nnz(~C(iy,ix)), ...
            'valid_symmetric_trials',sum([trials.direction]==1&[trials.valid]),'valid_one_sided_trials',sum([trials.direction]~=1&[trials.valid]),'trials',trials)]; %#ok<AGROW>
    end
end
fid=fopen(fullfile(root,'analysis','support_feasibility_audit_v2.json'),'w');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
disp('SUPPORT FEASIBILITY AUDIT COMPLETE');
end
