function run_ownership_pilot()
root=fileparts(fileparts(mfilename('fullpath')));addpath(genpath(fullfile(root,'third_party','LPAM_seam-cutting-main')));
prior=jsondecode(fileread(fullfile(root,'results','context_boundary_pilot_v1','pilot.json')));
out=fullfile(root,'results','ownership_boundary_pilot_v2');assert(~isfolder(out),'Refusing overwrite');mkdir(out);rows=struct([]);
for id=[1,10,18]
    d=load(fullfile(root,'results',sprintf('paper_vlfeat_pair%d_native',id),'intermediates.mat'));
    p=prior(find([prior.pair]==id,1));box=p.box;iy=box(1):box(2);ix=box(3):box(4);
    a0=d.a0(iy,ix);b0=d.b0(iy,ix);timer=tic;
    [w1,w2,s]=realign_context_boundary(d.warp1,d.warp2,box,a0,true,'ownership');
    assert(s.max_owned_perimeter_displacement<1e-12,'Owned boundary constraint failed');
    [a,b]=patchSeamEstimation(w1,w2,a0,b0);
    edge=false(size(a));edge([1,end],:)=true;edge(:,[1,end])=true;
    valid=edge&(a0|b0);
    s.boundary_label_changes=nnz(a(valid)~=a0(valid))+nnz(b(valid)~=b0(valid));
    assert(s.boundary_label_changes==0,'Local cut changed valid perimeter ownership');
    assert(~any(a&b,'all'),'Overlapping source labels');
    [img,score]=seamBlending(w1,w2,a,b);
    s.pair=id;s.mode='context_ownership';s.box=box;s.patch_metrics=score;s.seconds_including_score=toc(timer);
    rows=[rows,s]; %#ok<AGROW>
    imwrite(min(max(img,0),1),fullfile(out,sprintf('pair%d_ownership.png',id)));
    fprintf('OWNERSHIP PILOT %d\n',id);
end
fid=fopen(fullfile(out,'pilot.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(rows,PrettyPrint=true));fclose(fid);
end
