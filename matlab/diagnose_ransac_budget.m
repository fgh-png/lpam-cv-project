function diagnose_ransac_budget()
root=fileparts(fileparts(mfilename('fullpath')));repo=fullfile(root,'third_party','LPAM_seam-cutting-main');addpath(genpath(repo));
out=fullfile(root,'analysis','alignment_diagnosis'); rows=struct([]);
for id=1:20
    d=load(fullfile(out,sprintf('pair%d.mat',id)));
    params=struct('minPtNum',4,'iterNum',20000,'thDist',.01);
    [a,b]=homoRANSAC(d.x,d.y,params);H=calcHomo(a,b);
    row=struct('pair',id,'max_trials',20000,'inliers',size(a,2), ...
        'H_delta',norm(H/H(3,3)-d.Hsingle/d.Hsingle(3,3)), ...
        'same_inliers',isequal(a,d.a));
    if row.H_delta>1e-10
        l=dir(fullfile(repo,'Imgs',sprintf('%d_l.*',id)));r=dir(fullfile(repo,'Imgs',sprintf('%d_r.*',id)));
        im1=im2double(imread(fullfile(l.folder,l.name)));im2=im2double(imread(fullfile(r.folder,r.name)));
        [w1,w2]=homographyAlign(im1,im2,H);[aa,bb]=seamEstimationInDiff(w1,w2);
        [~,s]=seamBlending(w1,w2,aa,bb);row.initial_metrics=s;
    else
        ref=jsondecode(fileread(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'run.json')));
        row.initial_metrics=ref.metrics.initial;
    end
    save(fullfile(out,sprintf('budget_pair%d.mat',id)),'row','H','a','b');
    rows=[rows,row]; %#ok<AGROW>
    fprintf('BUDGET DIAGNOSIS %d/20 delta=%g\n',id,row.H_delta);
end
fid=fopen(fullfile(out,'budget_diagnosis.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
end
