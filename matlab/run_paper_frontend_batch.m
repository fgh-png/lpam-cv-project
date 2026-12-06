function run_paper_frontend_batch(pair_ids)
if nargin<1, pair_ids=1:20; end
root=fileparts(fileparts(mfilename('fullpath')));
for id=pair_ids
    name=sprintf('paper_vlfeat_pair%d_native',id);
    record=fullfile(root,'results',name,'run.json');
    if isfile(record)
        old=jsondecode(fileread(record));
        if strcmp(old.status,'completed'), continue; end
    end
    run_baseline(num2str(id),0,name,'vlfeat_paper');
    fprintf('PAPER FRONTEND CHECKPOINT %d\n',id);
end
end
