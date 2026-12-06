function diagnose_alignment()
root=fileparts(fileparts(mfilename('fullpath'))); repo=fullfile(root,'third_party','LPAM_seam-cutting-main');
addpath(genpath(repo)); run(fullfile(root,'third_party','vlfeat-0.9.21','toolbox','vl_setup.m'));
out=fullfile(root,'analysis','alignment_diagnosis'); if ~isfolder(out),mkdir(out);end
rows=struct([]); params=struct('minPtNum',4,'iterNum',2000,'thDist',.01);
% The 4-point DLT nullspace must be retained by MATLAB's legacy svd(A,0).
rng(0); A=randn(8,9); [~,~,V]=svd(A,0);
svdcheck=struct('V_size',size(V),'null_residual',norm(A*V(:,end)));
for id=1:20
    record=fullfile(out,sprintf('pair%d.mat',id));
    if isfile(record), d=load(record,'row'); rows=[rows,d.row]; continue;end %#ok<AGROW>
    l=dir(fullfile(repo,'Imgs',sprintf('%d_l.*',id)));r=dir(fullfile(repo,'Imgs',sprintf('%d_r.*',id)));
    im1=im2double(imread(fullfile(l.folder,l.name)));im2=im2double(imread(fullfile(r.folder,r.name)));
    [p1,f1]=vl_sift(single(rgb2gray(im1)),'PeakThresh',0,'edgethresh',500);
    [p2,f2]=vl_sift(single(rgb2gray(im2)),'PeakThresh',0,'edgethresh',500);
    m=vl_ubcmatch(f1,f2);x=p1(1:2,m(1,:)); y=p2(1:2,m(2,:));
    [a,b]=homoRANSAC(x,y,params); Hsingle=calcHomo(a,b);
    [c,d]=homoRANSAC(double(x),double(y),params); Hdouble=calcHomo(c,d);
    ref=jsondecode(fileread(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'run.json')));
    row=struct('pair',id,'matches',size(m,2),'inliers_single',size(a,2),'inliers_double',size(c,2), ...
        'historical_H_error',norm(Hsingle/Hsingle(3,3)-ref.features.H/ref.features.H(3,3)), ...
        'single_double_H_error',norm(Hsingle/Hsingle(3,3)-Hdouble/Hdouble(3,3)), ...
        'same_inliers',isequal(double(a),c));
    % Diagnostic intervention only: do not replace the strict reference.
    [w1,w2]=homographyAlign(im1,im2,Hdouble); [aa,bb]=seamEstimationInDiff(w1,w2);
    [~,s0]=seamBlending(w1,w2,aa,bb);
    row.double_initial_metrics=s0;
    save(record,'row','x','y','Hsingle','Hdouble','a','b','c','d');
    rows=[rows,row]; %#ok<AGROW>
    fprintf('ALIGNMENT DIAGNOSIS %d/20\n',id);
end
result=struct('svdcheck',svdcheck,'rows',rows,'note','Double precision is a controlled diagnostic variant, not the exact historical frontend.');
fid=fopen(fullfile(out,'diagnosis.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));fclose(fid);
end
