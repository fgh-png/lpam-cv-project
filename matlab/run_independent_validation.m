function run_independent_validation()
root=fileparts(fileparts(mfilename('fullpath')));
manifest=jsondecode(fileread(fullfile(root,'analysis','independent_input_manifest_frozen.json')));
frozen=jsondecode(fileread(fullfile(root,'configs','independent_frozen_v1.json')));
current=jsondecode(fileread(fullfile(root,'configs','adaptive_support_v1.json')));
assert(isequal(current,frozen.algorithm_config),'Configuration changed after freeze');
assert(strcmp(manifest.status,'input_review_complete'),'Input review is pending');
for i=1:numel(manifest.selected)
    row=manifest.selected(i);id=row.id;name=sprintf('independent_parallax_pair%d_native',id);
    record=fullfile(root,'results',name,'run.json');
    if isfile(record)
        old=jsondecode(fileread(record));assert(strcmp(old.status,'completed'),'Earlier external baseline failed');
    else
        inputs=cellfun(@(p)fullfile(root,p),row.inputs,'UniformOutput',false);
        run_baseline(num2str(id),0,name,'vlfeat_paper',inputs);
    end
end
run_adaptive_support_study([manifest.selected.id],'adaptive_support_independent_v1','independent_parallax');
end
