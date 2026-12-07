function data=prepare_project_pair(left_path,right_path)
% Recompute registration and initial seam from source images, never old caches.
assert(isfile(left_path)&&isfile(right_path),'Both input images must exist');
timer=tic;im1=im2double(imread(left_path));im2=im2double(imread(right_path));io=toc(timer);
parameters=struct('minPtNum',4,'iterNum',2000,'thDist',0.01);rng(0);
timer=tic;[warp1,warp2,features]=register_texture_vlfeat(im1,im2,parameters);registration=toc(timer);
timer=tic;[a0,b0]=seamEstimationInDiff(warp1,warp2);initial=toc(timer);
data=struct('warp1',warp1,'warp2',warp2,'a0',a0,'b0',b0,'features',features,'parameters',parameters, ...
    'input_sizes',{{size(im1),size(im2)}},'input_sha256',{{sha256_file(left_path),sha256_file(right_path)}}, ...
    'seconds',struct('input_io',io,'registration',registration,'initial_seam',initial));
end
