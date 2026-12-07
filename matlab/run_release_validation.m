function report=run_release_validation(scope)
% Recompute inputs/H/seams in this checkout, compare150 published references.
if nargin<1,scope='all';end
[root,policy]=project_setup();ref=jsondecode(fileread(fullfile(root,'configs','release_reference_v1.json')));
out=fullfile(root,'results','release_validation',scope);assert(~isfolder(out),'Use a new clean checkout or a different scope; never overwrite evidence');mkdir(out);
custom={'run_project','prepare_project_pair','apply_project_method','geometry_visibility_lpam','mexDenseSIFT','mexDiscreteFlow','graphCutMex','vl_sift','homoRANSAC'};paths=struct;
for k=1:numel(custom),name=custom{k};location=which(name);assert(startsWith(lower(location),lower(root)),'Dependency leaked outside clean checkout: %s',name);paths.(name)=location;end
manifest=jsondecode(fileread(fullfile(root,'source_manifest.json')));names=fieldnames(manifest.files);
% JSON path keys are transformed by jsondecode; use exact paths from helper list.
inventory=jsondecode(fileread(fullfile(root,'configs','upstream_verification_files.json')));
for k=1:numel(inventory),f=inventory(k);assert(strcmp(sha256_file(fullfile(root,'third_party','LPAM_seam-cutting-main',f.path)),f.sha256),'Upstream differs');end
report=struct('scope',scope,'status','running','release',version,'platform',computer,'dependency_paths',paths,'upstream_files_verified',numel(inventory),'pairs',struct([]));
for i=1:numel(ref.pairs)
    p=ref.pairs(i);
    if strcmp(scope,'smoke')&&~(strcmp(p.dataset,'fresh')&&p.id==1),continue;end
    if ~ismember(scope,{'all','smoke'})&&~strcmp(p.dataset,scope),continue;end
    pathsIn=cellfun(@(v)fullfile(root,v),p.inputs,'UniformOutput',false);data=prepare_project_pair(pathsIn{1},pathsIn{2});
    assert(isequal(data.input_sha256,p.input_sha256'),'Input SHA mismatch');
    herror=max(abs(data.features.H-p.H),[],'all');assert(herror<1e-8,'Registration H mismatch');
    row=struct('dataset',p.dataset,'id',p.id,'source',p.source,'H_max_error',herror,'seconds',data.seconds,'methods',struct([]));
    dest=fullfile(out,sprintf('%s_%d',p.dataset,p.id));mkdir(dest);
    for m=1:numel(p.methods)
        expected=p.methods(m);timer=tic;[a,b,x,y,regions]=apply_project_method(data,expected.method,policy);secs=toc(timer);
        [~,metrics]=panorama_seam_ssim_fast(x,y,a,b);error=max(abs(metrics(:)-expected.metrics(:)));assert(error<ref.metric_tolerance,'Metric mismatch %s/%d/%s',p.dataset,p.id,expected.method);
        img=im2uint8(min(max(x.*a+y.*b,0),1));imagehash=pixel_sha256(img);ahash=pixel_sha256(a);bhash=pixel_sha256(b);
        assert(strcmp(imagehash,expected.pixel_sha256)&&strcmp(ahash,expected.mask_a_sha256)&&strcmp(bhash,expected.mask_b_sha256),'Pixel/mask parity failure %s/%d/%s',p.dataset,p.id,expected.method);
        if ismember(expected.method,{'lpam','seam_only','visibility'}),imwrite(img,fullfile(dest,[expected.method '.png']));end
        row.methods=[row.methods,struct('method',expected.method,'metrics',metrics,'max_metric_error',error,'pixel_parity_passed',true,'mask_parity_passed',true,'seconds_correction',secs,'regions',regions)]; %#ok<AGROW>
        fprintf('CLEAN %s %s %s PASS\n',p.dataset,p.source,expected.method);
    end
    report.pairs=[report.pairs,row]; %#ok<AGROW>
    fid=fopen(fullfile(dest,'run.json'),'w');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);write_report();
end
report.status='completed';report.comparisons=sum(arrayfun(@(v)numel(v.methods),report.pairs));write_report();disp('CLEAN VALIDATION COMPLETE');
    function write_report()
        fid=fopen(fullfile(out,'validation.json'),'w');fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));fclose(fid);
    end
end
