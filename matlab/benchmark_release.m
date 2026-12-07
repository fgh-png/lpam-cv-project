function report=benchmark_release(repeats)
% Serial same-cache local-correction benchmark; excludes registration/final IO.
if nargin<1,repeats=3;end
assert(repeats>=3);[root,policy]=project_setup();ref=jsondecode(fileread(fullfile(root,'configs','release_reference_v1.json')));
methods={'lpam','seam_only','visibility'};out=fullfile(root,'results','release_benchmark');assert(~isfolder(out),'Refusing to overwrite timing evidence');mkdir(out);
clean=fullfile(root,'results','release_validation','all','validation.json');assert(isfile(clean),'Complete clean validation first');v=jsondecode(fileread(clean));assert(strcmp(v.status,'completed'));
% Recompute preparation for each pair; do not load source-workspace caches.
% One full warmup of each method on pair4 exercises all execution paths.
p=ref.pairs(4);input=cellfun(@(v)fullfile(root,v),p.inputs,'UniformOutput',false);d=prepare_project_pair(input{1},input{2});
for m=1:3,[~,~,~,~]=apply_project_method(d,methods{m},policy);end
report=struct('status','running','repeats',repeats,'methods',{methods},'matlab',version,'platform',computer, ...
    'scope','All20 native development pairs; serial correction only including candidate scoring and required geometry; excludes registration, initial seam, final evaluation, IO. One warmup per method on pair4; cyclic method order. Same installed MATLAB/toolboxes, normal desktop scheduling.', ...
    'records',struct([]));
for i=1:20
    p=ref.pairs(i);assert(strcmp(p.dataset,'development'));input=cellfun(@(v)fullfile(root,v),p.inputs,'UniformOutput',false);d=prepare_project_pair(input{1},input{2});
    for rep=1:repeats
        order=circshift(1:3,[0,mod(i+rep-2,3)]);
        for m=order
            method=methods{m};timer=tic;[a,b,x,y]=apply_project_method(d,method,policy);elapsed=toc(timer);
            % Verification is deliberately outside the timed section.
            expected=p.methods(strcmp({p.methods.method},method));img=im2uint8(min(max(x.*a+y.*b,0),1));
            assert(strcmp(pixel_sha256(img),expected.pixel_sha256)&&strcmp(pixel_sha256(a),expected.mask_a_sha256)&&strcmp(pixel_sha256(b),expected.mask_b_sha256),'Benchmark changed output');
            report.records=[report.records,struct('pair',p.id,'repeat',rep,'method',method,'seconds',elapsed,'output_parity_passed',true)]; %#ok<AGROW>
        end
    end
    write_report();fprintf('TIMING pair%d %d REPEATS COMPLETE\n',p.id,repeats);
end
report.status='completed';write_report();disp('REPEATED TIMING COMPLETE');
    function write_report()
        fid=fopen(fullfile(out,'timing.json'),'w');fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));fclose(fid);
    end
end
