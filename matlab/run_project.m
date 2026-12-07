function result=run_project(left_path,right_path,output_dir,method)
% RUN_PROJECT: stitch two RGB images with the fixed course main method.
% Example: run_project('left.jpg','right.jpg','results/my_demo','visibility')
if nargin<4,method='visibility';end
[~,policy]=project_setup();assert(~isfolder(output_dir),'Refusing to overwrite an existing output directory');
data=prepare_project_pair(left_path,right_path);timer=tic;
[a,b,x,y,regions]=apply_project_method(data,method,policy);correction=toc(timer);
timer=tic;[~,metrics]=panorama_seam_ssim_fast(x,y,a,b);evaluation=toc(timer);
img=im2uint8(min(max(x.*a+y.*b,0),1));
result=struct('status','completed','release',policy.release.release,'method',method,'matlab_release',version('-release'), ...
    'input_sizes',{data.input_sizes},'input_sha256',{data.input_sha256},'features',data.features, ...
    'metrics',metrics,'metric_names',{{'mean_rgb_l2','patch_psnr','patch_ssim','zncc_distance'}}, ...
    'pixel_sha256',pixel_sha256(img),'mask_a_sha256',pixel_sha256(a),'mask_b_sha256',pixel_sha256(b), ...
    'seconds',data.seconds,'regions',regions,'note','Official local consistency proxies; no ground-truth panorama.');
result.seconds.correction=correction;result.seconds.final_evaluation=evaluation;
timer=tic;mkdir(output_dir);imwrite(img,fullfile(output_dir,'panorama.png'));imwrite(a,fullfile(output_dir,'mask_a.png'));imwrite(b,fullfile(output_dir,'mask_b.png'));
result.seconds.output_image_io=toc(timer);
fid=fopen(fullfile(output_dir,'run.json'),'w');fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));fclose(fid);
fprintf('PROJECT %s SSIM %.8f -> %s\n',method,metrics(3),output_dir);
end
