function run_visibility_fresh_validation()
root=fileparts(fileparts(mfilename('fullpath')));
freeze=jsondecode(fileread(fullfile(root,'configs','visibility_fresh_frozen_v2.json')));
for k=1:numel(freeze.code_files)
    f=freeze.code_files(k);assert(strcmp(sha256_file(fullfile(root,f.path)),f.sha256),'Frozen code changed');
end
manifestpath='analysis/visibility_fresh_input_manifest_frozen.json';
assert(strcmp(sha256_file(fullfile(root,manifestpath)),freeze.input_manifest_sha256),'Frozen input manifest changed');
m=jsondecode(fileread(fullfile(root,manifestpath)));assert(strcmp(m.status,'input_review_complete'));
for id=1:numel(m.selected)
    try
        run_geometry_visibility_study(id,'geometry_visibility_fresh_v2',manifestpath);
    catch err
        dest=fullfile(root,'results','geometry_visibility_fresh_v2',sprintf('pair%d',id));if ~isfolder(dest),mkdir(dest);end
        row=struct('pair',id,'source',m.selected(id).source,'status','failed','error',struct('identifier',err.identifier,'message',err.message));
        fid=fopen(fullfile(dest,'run.json'),'w');fprintf(fid,'%s',jsonencode(row,PrettyPrint=true));fclose(fid);
        fprintf(2,'FRESH %s FAILED (retained): %s\n',m.selected(id).source,err.message);
    end
end
disp('FRESH VALIDATION FINISHED; FAILURES IF ANY RETAINED');
end
