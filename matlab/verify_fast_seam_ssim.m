function verify_fast_seam_ssim()
root=fileparts(fileparts(mfilename('fullpath')));rows=struct([]);
for id=1:20
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    timer=tic;[~,s0]=panorama_seam_ssim_fast(d.warp1,d.warp2,d.a0,d.b0);
    [~,s1]=panorama_seam_ssim_fast(d.corrected1,d.corrected2,d.a1,d.b1);
    err=abs([s0-d.score0,s1-d.score1]);
    rows=[rows,struct('pair',id,'errors',err,'seconds_for_two_scores',toc(timer))]; %#ok<AGROW>
    assert(max(err)<1e-10,'Batched scorer differs from upstream');
end
fid=fopen(fullfile(root,'analysis','batched_ssim_verification.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
disp('BATCHED SSIM VERIFIED ON 40 HISTORICAL STAGES');
end
